"""anki/cards/*.json を読み、Ankiに読み込めるTSVを anki/tsv/ に書き出す。

使い方: python3 build_tsv.py <科目フォルダ>/anki
"""
import collections
import glob
import hashlib
import html
import json
import os
import re
import sys

HEADER = [
    "#separator:tab",
    "#html:true",
    "#guid column:1",
    "#deck column:4",
    "#tags column:5",
]


def cell(s):
    s = html.escape(s or "", quote=False)
    return s.replace("\t", " ").replace("\r", "").replace("\n", "<br>")


def guid(front):
    return hashlib.sha1(front.strip().encode()).hexdigest()[:16]


def row(c):
    back = cell(c["back"])
    if c.get("extra"):
        back += "<br><br><small>" + cell(c["extra"]) + "</small>"
    if c.get("source"):
        back += "<br><small style='color:#888'>出典: " + cell(", ".join(c["source"])) + "</small>"
    tags = " ".join(t.replace(" ", "_") for t in c.get("tags", []))
    return "\t".join([guid(c["front"]), cell(c["front"]), back, c["deck"], tags])


def main(anki_dir):
    cards = []
    for f in sorted(glob.glob(os.path.join(anki_dir, "cards", "*.json"))):
        data = json.load(open(f, encoding="utf-8"))
        for c in data["cards"]:
            if not c.get("front") or not c.get("back") or not c.get("deck"):
                sys.exit(f"{f}: front/back/deck のないカードがある: {c}")
            cards.append(c)

    seen = {}
    for c in cards:
        g = guid(c["front"])
        if g in seen:
            print(f"警告: 表が同じカードがある: {c['front']!r}", file=sys.stderr)
        seen[g] = c

    out = os.path.join(anki_dir, "tsv")
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, "*.tsv")):
        os.remove(f)

    by_deck = collections.defaultdict(list)
    for c in cards:
        by_deck[c["deck"]].append(c)
    for deck, lst in sorted(by_deck.items()):
        name = re.sub(r"[/\\:]+", "_", deck.split("::", 1)[-1]) + ".tsv"
        with open(os.path.join(out, name), "w", encoding="utf-8") as fp:
            fp.write("\n".join(HEADER + [row(c) for c in lst]) + "\n")
        print(f"{len(lst):5d}  {deck}")
    with open(os.path.join(out, "all.tsv"), "w", encoding="utf-8") as fp:
        fp.write("\n".join(HEADER + [row(c) for c in cards]) + "\n")
    review = sum(1 for c in cards if "要確認" in c.get("tags", []))
    print(f"合計 {len(cards)} 枚 / {len(by_deck)} デッキ / 要確認 {review} 枚")


if __name__ == "__main__":
    main(sys.argv[1])
