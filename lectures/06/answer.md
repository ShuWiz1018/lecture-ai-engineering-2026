# 第6回 解答

## 演習

- 実行環境はWindowsのPowerShell、Python 3.12.10、Pydantic AI 2.57.0。APIキーはローカルの .env から読み込んだ。
- STEP 1では、直接登録したエージェントに search_materials と make_quiz、用語集MCPサーバーに glossary_search_glossary が表示された。ツールの名前、説明、引数がモデルへ渡ることを確認した。一覧表示はAPIキー不要で実行できた。
- STEP 2では、宿題の「3レベル」を質問した。gemini-3.5-flashで待ち時間が発生し、HTTP 503が表示された。成功時の [tool call] は未記録。
- STEP 3では、mcp-server-fetch==2026.11.11を追加した。glossaryとfetchの両サーバーが起動し、一覧に fetch_fetch が表示されることを本人が確認した。Web要約の成功時の [tool call] は未記録。
- STEP 4では、https://knowledge-mcp.global.api.aws に接続した。本人がAWSドキュメント検索の確認完了を報告した。実際の [tool call] 行・引数はこの回答には未記録。接続確認時の一覧には、aws_aws___read_documentation、aws_aws___search_documentation、aws_aws___list_regions、aws_aws___get_regional_availability、aws_aws___retrieve_skill があり、用語集・fetchと合わせて7ツールだった。

### 設定と気づき

app/mcp_servers.jsonにfetchとAWSを追加した。用語集とfetchはcommandで別プロセスを起動してstdioで通信し、AWSはURLで外部サーバーへ接続する。MCPクライアントが各サーバーからツール定義を取得するため、設定の追加で利用できるツールが増えることを確認した。

WindowsとOneDriveの環境では、fetchの初回取得時にハードリンクのエラーが出た。uvxの引数に --link-mode copy を追加すると接続できた。

モデルの混雑で503が発生する場合があり、ツール一覧の取得成功と、モデルを含む回答処理の完了を個別に確認する必要があった。実行ログの確認や設定作業にはAIの支援を利用した。

## 宿題

未着手。演習までの状態を保存し、後日、基礎・実装・発展から一つに取り組む。
