# 第8回のWindowsローカル実行

以下のコマンドはリポジトリ直下で実行する。

## MLflowの保存先

Windowsでは、書き込み中のSQLite DBと成果物をOneDriveの外に置く。

```text
%LOCALAPPDATA%\aie2026\lecture08\mlflow\
  mlflow.db
  artifacts\
```

`app.mlflow_store` がゲートとサーバーで共通の保存先を決める。Windows以外では従来の `.cache/mlflow/` を使う。個別に変える場合は `AIE_MLFLOW_DIR` で絶対パスを指定し、評価用とサーバー用の両ターミナルで同じ値を設定する。ゲート内で保存先を設定するため、`MLFLOW_TRACKING_URI` だけを変えても切り替わらない。

変更時点で既存の `.cache/mlflow/` の記録は見つからなかったため、データ移行は行っていない。保存先は記録またはサーバーの初回起動時に作成する。今後記録を移す場合は、DBのコピーだけでなく、成果物を指すURIの整合性も確認する。

## STEP 1：評価と記録

このコマンドはGemini APIを呼び出す。演習を開始するときに実行する。

```powershell
uv run --link-mode copy --frozen --env-file .env --with mlflow==3.18.0 python -X utf8 -m app.gate
```

## MLflowの画面

別のターミナルで次を実行する。資料の相対パス付き `mlflow server` コマンドの代わりに、共通の保存先を使う起動コマンドを使用する。

```powershell
uv run --link-mode copy --frozen --with mlflow==3.18.0 python -X utf8 -m app.mlflow_store
```

ブラウザで `http://127.0.0.1:5000` を開く。停止はサーバーのターミナルで `Ctrl+C`。

実験記録は自動ではOneDriveへバックアップされない。バックアップする場合は評価とサーバーを停止し、DBと成果物の一式を扱う。実行中のDBを単純コピーしない。
