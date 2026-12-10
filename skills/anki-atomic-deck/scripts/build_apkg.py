"""anki/cards/*.json を読み、Ankiに読み込める .apkg を anki/ に書き出す。

使い方: python3 build_apkg.py <科目フォルダ>/anki [--min 10]

- デッキは `<科目>::<単元>` の2階層にそろえる。カードJSONのサブデッキ
  （3階層目）はタグ `テーマ::<名前>` に移す。
- カードが --min 枚未満のデッキは `<科目>::その他` にまとめる。
- 表の文が同じカードは1枚にまとめ、source とタグを合わせる。
- GUID は表の文から作る（build_tsv.py と同じ）ので、作り直して読み込むと更新になる。
要: pip install genanki
"""
import argparse
import collections
import glob
import hashlib
import html
import json
import os
import sys

import genanki


def stable_id(s):
    return int(hashlib.sha1(s.encode()).hexdigest()[:8], 16) | (1 << 30)


def guid(front):
    return hashlib.sha1(front.strip().encode()).hexdigest()[:16]


def esc(s):
    return html.escape(s or "", quote=False).replace("\r", "").replace("\n", "<br>")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("anki_dir")
    ap.add_argument("--min", type=int, default=10)
    a = ap.parse_args()

    merged = collections.OrderedDict()
    for f in sorted(glob.glob(os.path.join(a.anki_dir, "cards", "*.json"))):
        for c in json.load(open(f, encoding="utf-8"))["cards"]:
            parts = c["deck"].split("::")
            deck = "::".join(parts[:2])
            tags = list(c.get("tags", []))
            if len(parts) > 2:
                tags.append("テーマ::" + "_".join(parts[2:]))
            key = c["front"].strip()
            if key in merged:
                m = merged[key]
                if m["back"].strip() != c["back"].strip():
                    print(f"注意: 表が同じで裏が違う: {key!r}\n  採用: {m['back']!r}\n  捨てた: {c['back']!r}", file=sys.stderr)
                m["source"] += [s for s in c.get("source", []) if s not in m["source"]]
                m["tags"] += [t for t in tags if t not in m["tags"]]
                continue
            merged[key] = dict(c, deck=deck, tags=tags, source=list(c.get("source", [])))

    cards = list(merged.values())
    subject = cards[0]["deck"].split("::")[0]
    count = collections.Counter(c["deck"] for c in cards)
    for c in cards:
        if count[c["deck"]] < a.min:
            c["deck"] = f"{subject}::その他"

    model = genanki.Model(
        stable_id(subject + "::model"), f"{subject} 一問一答",
        fields=[{"name": "表"}, {"name": "裏"}, {"name": "補足"}, {"name": "出典"}],
        templates=[{
            "name": "カード1",
            "qfmt": "{{表}}",
            "afmt": "{{FrontSide}}<hr id=answer>{{裏}}"
                    "{{#補足}}<br><br><small>{{補足}}</small>{{/補足}}"
                    "{{#出典}}<br><small style='color:#888'>出典: {{出典}}</small>{{/出典}}",
        }],
        css=".card{font-family:sans-serif;font-size:20px;text-align:center;}small{font-size:14px;}",
    )
    decks = {}
    for c in cards:
        d = decks.setdefault(c["deck"], genanki.Deck(stable_id(c["deck"]), c["deck"]))
        d.add_note(genanki.Note(
            model=model, guid=guid(c["front"]),
            fields=[esc(c["front"]), esc(c["back"]), esc(c.get("extra")), esc(", ".join(c["source"]))],
            tags=[t.replace(" ", "_") for t in c["tags"]],
        ))

    out = os.path.join(a.anki_dir, f"{subject}.apkg")
    genanki.Package(list(decks.values())).write_to_file(out)
    for name in sorted(decks):
        print(f"{len(decks[name].notes):5d}  {name}")
    print(f"合計 {len(cards)} 枚 / {len(decks)} デッキ -> {out}")


if __name__ == "__main__":
    main()
