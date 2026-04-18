# NANOBANANA PRO Slide Generator MCP Server

Gemini 2.5 Flash Image（NANOBANANA PRO）と python-pptx を使用してスライドを生成するMCPサーバー。

## セットアップ

```bash
pip install -r requirements.txt
```

## 環境変数

| 変数 | 説明 | デフォルト |
|------|------|----------|
| `GEMINI_API_KEY` | Google AI Studio API キー | 必須 |
| `NANOBANANA_MODEL` | 使用するモデル | `gemini-2.5-flash-image` |
| `SLIDE_OUTPUT_DIR` | 出力ディレクトリ | `./out` |

## Claude Code への登録

`.claude/settings.json` に追加:

```json
{
  "mcpServers": {
    "nanobanana-slides": {
      "command": "python",
      "args": ["server.py"],
      "env": {
        "GEMINI_API_KEY": "your-api-key"
      }
    }
  }
}
```

## 利用可能なツール

### `generate_slide_image`
単体で画像を生成して保存。

```
generate_slide_image(prompt="未来の都市", style="cyberpunk")
```

### `create_slide`
1枚のスライド（.pptx）を生成。画像プロンプト指定で画像付きスライドに。

```
create_slide(
  title="導入",
  bullets=["ポイント1", "ポイント2"],
  image_prompt="ロケット発射"
)
```

### `build_deck`
複数スライドを一括生成。

```
build_deck(
  outline=[
    {"title": "表紙", "bullets": [], "image_prompt": "プレゼンテーション表紙"},
    {"title": "課題", "bullets": ["課題A", "課題B"]},
    {"title": "解決策", "bullets": ["解決策1"], "image_prompt": "ソリューション", "image_style": "flat design"}
  ],
  filename="presentation.pptx"
)
```

## 出力

生成されたファイルは `SLIDE_OUTPUT_DIR`（デフォルト: `./out`）に保存されます。
