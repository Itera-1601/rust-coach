# Rust 10分（rust-coach）

Rustを1日5〜10分で学ぶ個人用PWA。GitHub Pagesで公開し、iPhoneのホーム画面に追加して使う。

- 全36レッスン：基礎 → 所有権 → データ設計 → 実用 → CLIを作る → Webサーバー（axum + sqlx）
- 1日の流れ：解説（TS / Ruby / Go との比較つき）→ コードを読むクイズ3問 → 間違えた問題の復習2問
- 今日のぶんが終わったら「次へ進む」で先に進める
- 記録は端末の localStorage に保存（設定からバックアップ／復元）

## ファイル

- `index.html` — 配信される本体（`build.py` で生成。直接編集しない）
- `src/lessons.js` — レッスン1〜21
- `src/lessons2.js` — レッスン22〜36
- `src/compare.js` — レッスン1〜21の TS / Ruby / Go 比較
- `src/app.js` — アプリ本体
- `src/template.html` — HTMLとCSS
- `sw.js` / `manifest.webmanifest` / `icon-*.png` — PWA用

## 更新手順

1. `src/` を編集
2. `python3 build.py` で `index.html` を再生成
3. コンテンツを変えたら `sw.js` の `CACHE` 名（例 `rust10-v2`）を上げる
4. commit & push
