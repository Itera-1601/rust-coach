# Code 10分（rust-coach）

Rust・TS/Node・React・インフラ・セキュリティを1日5〜10分で学ぶ個人用PWA。上部のタブで切り替え、進捗はタブごとに保存。GitHub Pagesで公開し、iPhoneのホーム画面に追加して使う。

- 全42レッスン：基礎 → 所有権 → データ設計 → 実用 → CLIを作る → Webサーバー（axum + sqlx）
- 各パートの最後に「比較で見るRust」（TS・Rubyと比べた強み・弱み）
- ネクストステップ：ハンズオン30ステージ（CodeCrafters の Build your own X 形式で grep / Shell / HTTPサーバー / Redis / Git を自作）
- 用語集（約130語）。本文の用語をタップすると説明が出る
- 1日の流れ：解説（TS / Ruby との比較・ありがちなバグ例つき）→ コードを読むクイズ3〜4問 → 間違えた問題の復習2問
- 今日のぶんが終わったら「次へ進む」で先に進める
- 記録は端末の localStorage に保存（設定からバックアップ／復元）

## React タブ

- react.dev の Learn の章立てに沿った34レッスン（解説・クイズは自作、各レッスンに公式ページへのリンク）
- 日本語 / A2レベルのやさしい英語を切り替え。英語モードでは単語をタップすると日本語の意味が出る（辞書はアプリ内なのでオフラインで使える）
- 教材は `tools/react_data.py`、英単語辞書は `tools/en_dict.py`
- 全レッスンのコードとクイズの答えは React 19 で実行して確認済み

## TS・Node タブ

- Node 入門（ゼロから14回）→ TypeScript 中級（10回）→ 現場の Web API（Express・zod・DB・ログ、6回）→ リリースと運用（Docker・CI・デプロイ・安全な停止・リリース・npm 公開、6回）
- 教材は `tools/ts_data.py`。全コードを tsc で型チェックし、Node 22 で実行して出力とクイズの答えを確認済み（`tools/verify_ts.py`）。Dockerfile と YAML は書式のみ確認
- ハンズオン（30ステージ）：Rust 版と同じ grep / Shell / HTTPサーバー / Redis / Git を TypeScript で作る。完成コードは `handson-ts/`（Rust 版と同じテストで動作確認済み、Git は本物と同じハッシュ）

## インフラ タブ

- Docker（9回）→ Kubernetes（10回）→ CI/CD（8回）→ Terraform（7回）→ 運用と観測（5回）。AWS（ECR・EKS・ECS）中心
- 教材は `tools/infra_data.py`。Kubernetes の YAML は v1.37 のスキーマで検証、GitHub Actions は actionlint、compose は `docker compose config`、Terraform は構文チェック（`tools/verify_infra.py`）。実際のクラスタやクラウドでは未実行

## セキュリティ タブ

- Web 開発者向け。基礎（5回）→ Webの脆弱性（10回）→ 認証と認可（6回）→ クラウドとインフラ（7回）→ サプライチェーンとCI（4回）→ 検知と対応（4回）
- 形式は「穴探し」：危ないコードと直したコードを読んで答える
- ハンズオン（19ステージ）：穴だらけの TODO API を直す / JWT の検証 / シークレットスキャナ / レート制限 を TypeScript で作る。完成コードとテストは `handson-sec/`
- 教材は `tools/sec_data.py`。TS は tsc で型チェックし Node 22 で実行して出力を確認、YAML は actionlint・Kubernetes のスキーマ、Terraform は構文、ハンズオンはテストで確認（`tools/verify_sec.py`）
- クイズでは、その回のコードを「この回のコード」として表示（復習では最初から開く）

## ファイル

- `index.html` — 配信される本体（`build.py` で生成。直接編集しない）
- `src/lessons.js` — レッスン1〜21
- `src/lessons2.js` — レッスン22〜36
- `src/versus.js` — 比較で見るRust（id 101〜106、各パートの最後）
- `src/glossary.js` — 用語集
- `tools/handson_data.py` — ハンズオンの教材（`build.py` が `src/handson.gen.js` を生成）
- `handson/<名前>/` — ハンズオンの完成コード（cargo でビルド・動作確認済み）
- `src/compare.js` — TS / Ruby 比較、ありがちなバグ例、「Rustならどうなる？」問題
- パートの並び順は `src/app.js` の `PARTS`
- `src/app.js` — アプリ本体
- `src/template.html` — HTMLとCSS
- `sw.js` / `manifest.webmanifest` / `icon-*.png` — PWA用

## 更新手順

1. `src/` や `tools/handson_data.py` を編集
2. `python3 build.py` で `index.html` を再生成
3. コンテンツを変えたら `sw.js` の `CACHE` 名（例 `rust10-v2`）を上げる
4. commit & push
