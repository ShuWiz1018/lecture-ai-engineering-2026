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

### 基礎（実行確認済み）

- app/mcp_server.py に `server.tool()(tools.get_lecture_summary)` を追加した。
- 接続設定とエージェント本体を変更せず、公開ツール一覧に glossary_get_lecture_summary が増えることを確認した。全体のツール数は8個になった。
- 本人が「第2回では何を学びますか？」を gemini-3.5-flash-lite で実行した。traceは `glossary_get_lecture_summary({'lecture': 2})`。返り値には第2回の講義概要が入り、最終回答ではファインチューニングとLoRAなどの内容を説明した。
- 入力5,942トークン、出力277トークン、モデル応答2回。既存テスト22件が合格した。
- サーバー側で公開する関数を追加すると、クライアントが接続時に新しいツール定義を取得して利用できることを確認した。

### 実装

make_quizをMCPで公開した。ローカルMCP経由でlecture=99を渡すと「第99回の用語は見つかりませんでした。」が通常の結果として返り、is_error=Falseであることを確認した。既存テスト22件が合格した。

本人がgemini-3.5-flash-liteで「第99回のクイズを作って」を実行した初回は、入力2,779・出力101トークン、モデル応答1回で、ツール呼び出しは発生しなかった。モデル自身が存在しない可能性を案内したため、ツールの返り値をモデルが受け取ったことは未確認。その後、make_quizのdocstringに、範囲外と思われる回も指定された回を渡して確認する旨を追記した。再実行では `glossary_make_quiz({'lecture': 99})` が呼ばれ、返り値「第99回の用語は見つかりませんでした。」を最終回答に使った。入力5,696・出力28トークン、モデル応答2回だった。

関数を公開してもモデルが必ず呼ぶとは限らず、docstringの使いどころと例外的な入力の説明がツール選択に影響することを、この変更前後の実行で観察した。範囲外の入力は既存の案内文をreturnし、例外としてraiseする比較は実施していない。
