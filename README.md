# anki-atomic-deck

試験問題のJSON（`questions.json` など）から、問題を解くのに要る知識を1つずつ取り出し、一問一答（表1つ・裏1つ）のAnkiカードにする Claude Code 用のスキルです。単元ごとにデッキを分けて、Anki／AnkiDroid に読み込める `.apkg` と TSV を書き出します。

## 入れ方

### プラグインとして入れる（Claude Code）

```
/plugin marketplace add lactam6/anki-atomic-deck
/plugin install anki-atomic-deck@anki-atomic-deck
```

### フォルダをコピーして入れる

`skills/anki-atomic-deck/` を次のどちらかにコピーします。

- すべてのプロジェクトで使う：`~/.claude/skills/anki-atomic-deck/`
- 1つのプロジェクトで使う：`<プロジェクト>/.claude/skills/anki-atomic-deck/`

## 必要なもの

- Python 3
- `.apkg` を作るとき：`pip install genanki`（`skills/anki-atomic-deck/scripts/requirements.txt`）

## 使い方

Claude Code で「この分野をAnki化して」「一問一答カードにして」のように頼むと、スキルが使われます。入力の形、カードの書き方、デッキの分け方は [SKILL.md](skills/anki-atomic-deck/SKILL.md) に書いてあります。

スクリプトだけを使うこともできます。

```
python3 skills/anki-atomic-deck/scripts/build_apkg.py <科目フォルダ>/anki   # .apkg
python3 skills/anki-atomic-deck/scripts/build_tsv.py  <科目フォルダ>/anki   # TSV
```

## 構成

```
.claude-plugin/        プラグインとマーケットプレイスの設定
skills/anki-atomic-deck/
  SKILL.md             スキル本体
  scripts/             .apkg と TSV を作るスクリプト
```

## ライセンス

MIT（[LICENSE](LICENSE)）
