# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "wLaoooYIl62rRhr3LpcUN2ME5TSAPDCbkJJ6kz9TmP8="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
- STEP 4 の `cloudfront_distribution_id`：`E2ECCUY1Z2XRUX`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/1.1 401 Unauthorized`
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

ユーザーが実行・共有したログを記録。端末表示による行の折り返しだけを整えた。

```text
2026-12-06T16:22:12 Using model: us.amazon.nova-lite-v1:0
2026-12-06T16:22:13 Bedrock response: {"output": {"message": {"content": [{"text": "申し訳ありませんが、リアルタイムの気象情報を提供できません。最新の名古屋の天気予報を知りたい場合は、天気予報ウェブサイトや気象アプリ、放送局のウェブサイトなどを利用することをおすすめします。例えば、日本気象協会やYahoo!天気、Weather.comなどのサイトやアプリが便利です。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 9, "outputTokens": 75, "totalTokens": 84, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-06T16:22:13 REPORT RequestId: 00ca2c61-1b16-4554-b6d6-060b65dff5da Duration: 3053.21 ms Billed Duration: 3439 ms Memory Size: 128 MB Max Memory Used: 90 MB Init Duration: 385.40 ms
2026-12-06T16:22:44 Using model: us.amazon.nova-lite-v1:0
2026-12-06T16:22:45 Bedrock response: {"output": {"message": {"content": [{"text": "申し訳ありませんが、リアルタイムの人口統計情報は提供できません。日本の最新の人口統計を知りたい場合は、政府の機関や統計局のウェブサイトをチェックすることをお勧めします。例えば、総務省統計局のホームページや日本政府のウェブサイトでは、最新の人口統計情報が更新されています。\n\n2023年1月1日時点での日本の総人口は約1億2490万人でしたが、最新の数字は公式の統計を参照してください。人口は年々変化するため、最新の情報が重要です。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 93, "outputTokens": 129, "totalTokens": 222, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-06T16:22:45 REPORT RequestId: 1a339e2b-cb31-415f-96e0-0e29e53eb885 Duration: 1261.34 ms Billed Duration: 1262 ms Memory Size: 128 MB Max Memory Used: 90 MB
2026-12-06T16:22:53 Using model: us.amazon.nova-lite-v1:0
2026-12-06T16:22:53 Bedrock response: {"output": {"message": {"content": [{"text": "こんにちは！今日は何かお手伝いできることはありますか？天気予報、ニュース、何かの質問、あるいは単に挨拶を交わすのも良いですね。何でもお気軽にお尋ねください！"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 228, "outputTokens": 55, "totalTokens": 283, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-06T16:22:53 REPORT RequestId: 5ea94917-bb63-4154-af6d-a5b3bf9094ca Duration: 854.72 ms Billed Duration: 855 ms Memory Size: 128 MB Max Memory Used: 90 MB
```

- 気づき・疑問：

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：基礎・実装・発展1に取り組んだ。発展2は未実施。実際の実施順は基礎のデプロイ・動作確認 → 発展1のGemini接続 → 基礎の記録整理・月額試算 → 実装の出力上限比較で、課題の指定順とは異なる。
- やったこと：TerraformでAWS上に認証付きチャットアプリを構築し、ブラウザでの会話、未認証APIの401応答、Lambdaログを確認した。Nova Liteの実測トークン数から月額推論料金を試算した。発展1では接続先をGeminiへ変更し、APIキーをSecrets Managerから取得する処理を実装・適用した。実装レベルでは最大出力を512から128へ変更して同じ質問を比較し、比較後に512へ戻す計画を適用した。
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：動作は演習のSTEP 5のログを参照。公開範囲・構成・月額試算は以下に記録。
- AI ツールを使った箇所と、自分で確かめた範囲：Codexを使い、課題の読み取り、Gemini接続・エラー処理・Secret取得処理のコード変更、テスト、Terraform差分の確認補助、料金計算、answer.mdの整理を行った。自分ではAWSのSSO認証、Secret登録、APIの単発確認、plan・apply、ブラウザでの会話と会話クリア、未認証APIの呼び出し、ログ取得を実行し、結果を共有した。Gemini接続時の関連テストを含む34件の成功を確認し、出力上限変更時にはLambda関連12件のテストが成功した。実APIで発生していないエラーのモック検証と、実際のクラウド実行結果は区別して記録した。復元用applyは完了したが、復元後の回答・トークン数は未確認。
- 気づき・疑問：



#### 基礎：公開範囲

- 画面：CloudFrontのURLにアクセスすると、ログイン前でも画面の静的ファイルとログイン画面を取得できる。URLを知っていることだけではチャットを利用できない。画面ファイルを置くS3バケットは直接公開せず、Origin Access Control（OAC）とバケットポリシーによって、指定のCloudFrontからの読み取りを許可している。
- 利用者・サインアップ：Terraformの `allowed_emails` に指定してCognitoへ作成した利用者が、招待メールの仮パスワードと初回のパスワード変更を経てログインする。画面は `hideSignUp`、Cognitoは `allow_admin_create_user_only = true` としており、利用者自身による新規登録を許可していない。
- API：`POST /chat` はインターネットから到達できるが、API GatewayがCognitoのトークンを検証する。画面はログイン後のIDトークンを `Authorization` ヘッダーに付けて送る。有効なトークンがなければチャット処理を実行できない。認証情報なしで直接POSTした結果は、演習で記録した `HTTP/1.1 401 Unauthorized` だった。CORS確認用の `OPTIONS` は認証なしで応答するが、チャットを実行する入口ではない。

画面・S3・サインアップの公開範囲は `frontend_hosting.tf`、`cognito.tf`、`frontend/src/App.jsx` の設定・コードで確認し、APIの認証は `api_gateway.tf` と実際の401応答で確認した。

#### 基礎：構成

| 役割 | 対応するサービス・リソース | 今回の使い方 |
|---|---|---|
| 画面ファイルの保存 | S3：`aws_s3_bucket.website` | ビルドしたHTML・JavaScript・CSS等を保存する。バケット自体は公開しない。 |
| 画面の配信 | CloudFront：`aws_cloudfront_distribution.website` | HTTPSで画面を配信し、OACを使ってS3からファイルを取得する。 |
| 利用者の認証 | Cognito：`aws_cognito_user_pool.chatbot`、`aws_cognito_user.allowed`、`aws_cognito_user_pool_client.chatbot` | 招待した利用者のログインとトークン発行を担う。 |
| APIの入口・認証 | API Gateway：`aws_api_gateway_rest_api.chatbot`、`aws_api_gateway_authorizer.cognito` | `POST /chat` のトークンを検証し、認証済みのリクエストをLambdaへ渡す。 |
| 会話処理 | Lambda：`aws_lambda_function.chat` | 入力と会話履歴を受け取り、LLMを呼び出し、回答を画面へ返す。 |
| LLMの推論 | 初回：Amazon BedrockのNova Lite／発展1：Gemini Developer API | 初回デプロイではNova Liteを使用。現在はLambdaから外部のGemini APIを呼び、`gemini-3.5-flash-lite` を使用する。Geminiモデル自体をAWS上に配置したわけではない。 |
| GeminiのAPIキー保管 | Secrets Manager：Terraform外で登録したSecret | Lambdaが実行時にキーを取得する。Terraformでは `data.aws_secretsmanager_secret.gemini_api_key` によりメタデータのみ参照する。 |
| AWSリソースへの操作権限 | IAM：`aws_iam_role.chat_lambda` と各ポリシー | Lambdaにログ出力・Bedrock呼び出し等の権限を付与する。発展1では対象Secretの読み取り権限も追加した。 |
| 実行ログ | CloudWatch Logs：`aws_cloudwatch_log_group.chat_lambda` | 使用モデル、トークン数、実行時間、エラー等を確認する。 |
| Terraformの状態保存 | セットアップスクリプトで別途作成したS3のstate用バケット | インフラの管理状態を保存する。画面ファイル用S3とは別で、チャットのリクエスト処理には使わない。 |

基本の処理経路は「ブラウザでCognitoへログイン → トークン付きでAPI Gatewayへ送信 → Lambda → LLM → Lambdaから画面へ回答」。画面の取得はCloudFront・S3、現在のGemini APIキーの取得はLambda・Secrets Managerという別の経路になる。上表のリソース名と役割はTerraform定義で確認した。

#### 基礎：月額推論料金の試算

確認日：2026-12-07（日本時間）。演習時の `us.amazon.nova-lite-v1:0`、呼び出し元 `us-east-1`、オンデマンド通常推論を対象とする。発展1で切り替えたGeminiの料金とは区別する。

- 月間質問数の仮定：利用者100人 × 1人1日10回 × 月20日 = 20,000回。実測利用者数・請求件数ではなく、教材例を採用した仮定。
- ログの実測値：入力9／出力75、入力93／出力129、入力228／出力55トークンの3件。
- 1回平均：入力 `(9 + 93 + 228) / 3 = 110`、出力 `(75 + 129 + 55) / 3 = 259/3 ≒ 86.3333` トークン。会話履歴を含む入力の平均であり、全件に履歴を再加算しない。
- 確認した単価：入力は1,000トークン当たり0.00006 USD、出力は1,000トークン当たり0.00024 USD（100万トークン当たり、それぞれ0.06 USD・0.24 USD）。
- 出典：[Amazon Bedrock公式料金ページ](https://aws.amazon.com/bedrock/pricing/)と[公式Price Listのバージニア北部データ](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrock/current/us-east-1/index.json)。`model=Nova Lite`、`feature=On-demand Inference`、`inferenceType=Input tokens / Output tokens` の項目を確認。単価の適用開始日は2026-12-01。USのクロスリージョン推論は呼び出し元リージョンに基づく課金として、[AWSの公式説明](https://aws.amazon.com/about-aws/whats-new/2024/08/amazon-bedrock-cross-region-inference/)も確認した。Batch・カスタムモデル・プロビジョンドスループットの単価は使用しない。

```text
月間入力トークン = 20,000 × 110 = 2,200,000
月間出力トークン = 20,000 × (259/3) ≒ 1,726,666.67

入力料金 = 20,000 × 110 × 0.06 / 1,000,000 = 0.1320 USD
出力料金 = 20,000 × (259/3) × 0.24 / 1,000,000 = 0.4144 USD
月額推論料金 = 0.1320 + 0.4144 = 0.5464 USD（約0.55 USD／月）
```

無料枠・クレジット・税を適用する前の推論料金。Lambda、API Gateway、CloudFront、S3、CloudWatch Logs等の料金はこの金額に含めない。現在のGemini版では、Gemini APIとSecrets Managerの料金も別に考える。

3件の短い会話だけを使った概算であり、月間の全要求が同じトークン分布を持つと仮定している。長文、長い会話履歴、再試行が増えれば、費用も増える。今回の計算のために実際に20,000回のAPI呼び出しは行っていない。

### 実装 の記録

- 変更したところと理由：Gemini呼び出しの `generationConfig.maxOutputTokens` だけを512から128へ変更した。モデル・temperature・topPは変えず、出力上限を小さくしたときの回答の長さ・終了理由・トークン数を比較した。今回は発展1を先に実施したため、指定された順番とは異なり、Gemini版を基準に実装レベルの比較を後から行った。
- plan の差分（最後の行と、変わるリソース）：`Plan: 0 to add, 1 to change, 0 to destroy.`。`aws_lambda_function.chat` の更新（in-place）で `source_code_hash` が変わる計画だった。ユーザーが適用し、`Apply complete! Resources: 0 added, 1 changed, 0 destroyed.` を確認。Lambdaの更新は7秒で完了した。
- 変更の前後の結果（同じ質問での違い）：会話をクリアし、「Terraformとは何ですか。state、plan、apply、destroyの役割と、初心者が注意すべき点を、それぞれ具体例付きで詳しく説明してください。」と質問した。モデルはいずれも `gemini-3.5-flash-lite`。変更前はstate・planを説明してapplyの見出しまで進んだが、変更後はTerraformの概要と次の見出し直後で途切れ、各概念の説明に到達しなかった。

| 比較項目 | 変更前 | 変更後 |
|---|---|---|
| maxOutputTokens | 512 | 128 |
| ログの呼び出し開始時刻（UTC） | 2026-12-06T17:54:49 | 2026-12-06T17:57:24 |
| 入力トークン数 | 33 | 33 |
| 出力トークン数 | 508 | 124 |
| 合計トークン数 | 541 | 157 |
| finishReason | MAX_TOKENS | MAX_TOKENS |
| Lambda実行時間 | 2364.35ms | 3767.86ms |
| Init Duration | 記載なし | 331.82ms |

出力は384トークン（約75.6%）減ったが、質問に必要な説明も大きく欠けた。両方とも `MAX_TOKENS` で終了しており、この質問には変更前の512でも上限が足りなかった。上限を下げれば回答を要約し直して完結するとは限らず、途中で切れる場合があることを確認した。実行時間は今回むしろ増えており、出力が短ければ必ず速くなるとは言えない。変更後は初期化を含み、各1件の比較のため、速度の一般的な優劣は判断しない。

補足：変更前の17:50:50のログも入力33・出力508・終了理由 `MAX_TOKENS` だった。17:52:48のログは入力575で会話履歴が含まれた可能性があり、比較表から除外した。以前に適用後として報告された回答も、apply前だったため変更後の結果には使わない。

- 戻し方と、戻した結果：比較後、ローカルの `maxOutputTokens` を128から512へ戻した。Geminiへの接続変更も同じファイルに含まれるため、ファイル全体の `git restore` は使っていない。ユーザーが復元用の `implementation-restore.tfplan` をapplyし、`Apply complete! Resources: 0 added, 1 changed, 0 destroyed.` を確認。Lambdaの更新は7秒で完了した。ローカルでは512へ戻しており、復元用計画の適用は完了した。ただし、復元用planの差分と、復元後に実際に生成した回答・トークン数は未確認。復元時点ではGeminiへの接続を維持し、その後、片付け時にAWS環境を削除した。

### 発展1 の記録

- 接続先とモデル：BedrockのNova Liteから、Gemini Developer APIの `gemini-3.5-flash-lite` に変更した。
- APIの仕様：`generateContent` にPOSTし、`x-goog-api-key` ヘッダーで認証する。会話を `contents`・`parts` に変換し、assistant役をGeminiのmodel役へ対応させる。応答のテキストを取り出し、画面に返す形式は維持した。
- キー管理：APIキーをSecrets Managerに登録し、Lambdaが実行時に取得する。TerraformにはSecretのARNと対象Secretの読み取り権限だけを設定し、キー本体は渡さない。
- 失敗と修正：Secret登録時に `.env` が見つからなかったため、パスを `../../.env` に修正して登録できた。実APIのエラーは未観測。429・503・タイムアウト等の処理はモックで検証した。
- デプロイ：planはIAMポリシー追加1件とLambda更新1件で、削除なし。適用結果は `Apply complete! Resources: 1 added, 1 changed, 0 destroyed.`。
- 動作確認：ローカルの単発API呼び出しで回答を確認し、AWS適用後もLambdaログでGeminiの正常終了を確認した。テスト34件とTerraformのvalidateが成功した。
- 元に戻した結果：発展2は実施せず、Bedrockへの復元は未実施。Gemini版での確認後、最終的にAWS環境を削除した（片付け欄を参照）。

AWS上の確認結果（2026-12-06 17:25:28 UTC）：

```text
model: gemini-3.5-flash-lite
finishReason: STOP
入力: 9 tokens / 出力: 38 tokens / 合計: 47 tokens
Lambda実行時間: 4824.29 ms
```

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：実施済み（2026-12-07、日本時間）。第7回アプリのTerraform管理リソース37件とstate用バケットを削除した。GeminiのSecretは7日間の復旧期間付きで削除予約済み。
- `terraform destroy` の最後の行：`terraform plan -destroy` で削除のみの計画を確認し、保存した計画をapplyした。完了行は `Apply complete! Resources: 0 added, 0 changed, 37 destroyed.`。削除後の `terraform state list` は0件だった。
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：WindowsのPowerShellとAWS CLIで同等の処理を実施。stateが空であること、backendの対象名とバケット所有者が講座用アカウントに一致することを確認し、全バージョン・削除マーカー計30件とバケットを削除した。`backend.hcl` も削除済み。結果：`state用バケット: 削除完了`。

補足：Terraform外で登録した `simplechat/gemini-api-key` は別途、`--recovery-window-in-days 7` で削除予約し、メタデータのDeletedDateを確認した。完全削除までは復旧期間が残る。Google側のAPIキー本体やローカルの.envは削除・無効化していない。
