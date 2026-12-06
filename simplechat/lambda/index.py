# lambda/index.py
import json
import os
import boto3
import re  # 正規表現モジュールをインポート
from datetime import datetime, timedelta, timezone
from botocore.config import Config
from botocore.exceptions import ClientError
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


# Lambda コンテキストからリージョンを抽出する関数
def extract_region_from_arn(arn):
    # ARN 形式: arn:aws:lambda:region:account-id:function:function-name
    match = re.search('arn:aws:lambda:([^:]+):', arn)
    if match:
        return match.group(1)
    return "us-east-1"  # デフォルト値

# グローバル変数としてクライアントを初期化（初期値）
bedrock_client = None
bedrock_region = None

# モデルID
MODEL_ID = os.environ.get("MODEL_ID", "us.amazon.nova-lite-v1:0")

# キー本体は環境変数・Terraformには置かず、実行時に取得してメモリ内に保持する。
GEMINI_API_KEY_SECRET_ARN = os.environ.get("GEMINI_API_KEY_SECRET_ARN", "")
gemini_api_key = None


class GeminiError(Exception):
    """外部APIの失敗を、秘密情報を含まないメッセージで扱う。"""

    def __init__(self, message, status_code=502):
        super().__init__(message)
        self.status_code = status_code


def get_gemini_api_key(context):
    global gemini_api_key
    if gemini_api_key is None:
        if not GEMINI_API_KEY_SECRET_ARN:
            raise GeminiError("Gemini secret ARN is not configured")
        client = boto3.client(
            "secretsmanager",
            region_name=extract_region_from_arn(context.invoked_function_arn),
            config=Config(connect_timeout=2, read_timeout=3,
                          retries={"total_max_attempts": 1}),
        )
        value = client.get_secret_value(SecretId=GEMINI_API_KEY_SECRET_ARN).get("SecretString")
        if not isinstance(value, str) or not value.strip():
            raise GeminiError("Gemini secret must contain a non-empty API key")
        gemini_api_key = value.strip()
    return gemini_api_key


def invoke_gemini(messages, context):
    payload = {
        "contents": [
            {"role": "model" if msg["role"] == "assistant" else "user",
             "parts": [{"text": msg["content"]}]}
            for msg in messages
        ],
        "generationConfig": {
            "maxOutputTokens": 512,
            "temperature": 0.7,
            "topP": 0.9,
        },
    }
    request = Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_ID}:generateContent",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json",
                 "x-goog-api-key": get_gemini_api_key(context)},
        method="POST",
    )
    # API Gatewayは29秒、Lambdaは30秒。外部APIで長時間リトライしない。
    timeout = min(20.0, context.get_remaining_time_in_millis() / 1000 - 2)
    if timeout <= 0:
        raise GeminiError("Not enough time left to call Gemini", 504)
    try:
        with urlopen(request, timeout=timeout) as response:
            body = json.load(response)
    except HTTPError as error:
        # エラー本文・ヘッダーはキーや入力を含む可能性があるため記録しない。
        status = error.code if error.code in (429, 503) else 502
        error.close()
        raise GeminiError(f"Gemini API returned HTTP {error.code}", status) from None
    except TimeoutError:
        raise GeminiError("Gemini request timed out", 504) from None
    except URLError:
        raise GeminiError("Could not connect to Gemini", 502) from None

    if not isinstance(body, dict):
        raise GeminiError("Gemini returned an invalid response")
    candidates = body.get("candidates") or []
    if not candidates:
        raise GeminiError("Gemini returned no candidates; check prompt feedback")
    candidate = candidates[0]
    parts = candidate.get("content", {}).get("parts", [])
    text = "".join(part["text"] for part in parts
                   if isinstance(part.get("text"), str) and not part.get("thought", False))
    # thoughtSignature等を含む生レスポンスやAPIキーはログへ出さない。
    print("Gemini response:", json.dumps({
        "finishReason": candidate.get("finishReason"),
        "usageMetadata": body.get("usageMetadata", {}),
    }, ensure_ascii=False))
    if not text.strip():
        raise GeminiError(f"Gemini returned no text (finishReason={candidate.get('finishReason')})")
    return text

# ------------------------------------------------------------
# 共有の Bedrock への切り替え
# 第 7 回の授業のための一時的な仕組み。最終課題などでは利用不可。
# 共有のロールは宿題提出期限のあとに消える。
#
# 自分のアカウントで Bedrock がまだ使えない（アカウントの確認中、または 1 日の
# トークン数の枠が 0）ときだけ、運営のアカウントにある共有のロールを引き受けて、
# そちらの Bedrock を呼ぶ。使えるのは Amazon Nova のモデルだけ。
# ------------------------------------------------------------
SHARED_BEDROCK_ROLE_ARN = os.environ.get("SHARED_BEDROCK_ROLE_ARN", "")
use_shared_bedrock = False   # 一度切り替えたら、この Lambda が動いている間は共有のほうを使う
shared_bedrock_client = None
shared_bedrock_expiration = None


def cannot_use_own_bedrock(error):
    # 自分のアカウントの Bedrock が使えないことを表すエラーかどうか
    if not isinstance(error, ClientError):
        return False
    code = error.response.get("Error", {}).get("Code", "")
    message = error.response.get("Error", {}).get("Message", "")
    return ((code == "AccessDeniedException" and "being verified" in message)
            or (code == "ThrottlingException" and "tokens per day" in message))


def get_shared_bedrock_client():
    # 共有のロールを引き受け、その一時的な認証情報で Bedrock のクライアントを作る。
    # 認証情報は 1 時間で切れるので、残りが 5 分を切ったら作り直す
    global shared_bedrock_client, shared_bedrock_expiration
    now = datetime.now(timezone.utc)
    if shared_bedrock_client is None or shared_bedrock_expiration - now < timedelta(minutes=5):
        sts = boto3.client('sts', region_name=bedrock_region)
        credentials = sts.assume_role(
            RoleArn=SHARED_BEDROCK_ROLE_ARN,
            RoleSessionName="simplechat-shared-bedrock"
        )["Credentials"]
        shared_bedrock_client = boto3.client(
            'bedrock-runtime',
            region_name=bedrock_region,
            aws_access_key_id=credentials["AccessKeyId"],
            aws_secret_access_key=credentials["SecretAccessKey"],
            aws_session_token=credentials["SessionToken"]
        )
        shared_bedrock_expiration = credentials["Expiration"]
    return shared_bedrock_client


def invoke_bedrock(**kwargs):
    # まず自分のアカウントの Bedrock を呼び、使えないときだけ共有のほうに切り替える
    global use_shared_bedrock
    if not use_shared_bedrock:
        try:
            return bedrock_client.invoke_model(**kwargs)
        except ClientError as error:
            if not SHARED_BEDROCK_ROLE_ARN or not cannot_use_own_bedrock(error):
                raise
            print("This account cannot use Bedrock yet:", error.response["Error"]["Code"])
            print("Switching to the shared Bedrock role (temporary, for lecture 7):", SHARED_BEDROCK_ROLE_ARN)
            use_shared_bedrock = True
    return get_shared_bedrock_client().invoke_model(**kwargs)

# 1 回のリクエストで受け付ける量の上限（Bedrock の料金が増えすぎないようにする）
MAX_MESSAGE_CHARS = 4000     # 1 つのメッセージの文字数
MAX_HISTORY_MESSAGES = 20    # モデルに送る会話の履歴の数（古いものから捨てる）

# 画面に返す HTTP ヘッダー（CORS）
RESPONSE_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
    "Access-Control-Allow-Methods": "OPTIONS,POST"
}


# リクエストの内容に誤りがあるときに使う例外（400 を返す）
class BadRequest(Exception):
    pass


def make_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": RESPONSE_HEADERS,
        "body": json.dumps(body)
    }


# リクエストボディを確かめ、メッセージと会話履歴を取り出す
def parse_request(event):
    try:
        body = json.loads(event.get('body') or '')
    except json.JSONDecodeError:
        raise BadRequest("request body must be JSON")
    if not isinstance(body, dict):
        raise BadRequest("request body must be a JSON object")

    message = body.get('message')
    if not isinstance(message, str) or not message.strip():
        raise BadRequest("message must be a non-empty string")
    if len(message) > MAX_MESSAGE_CHARS:
        raise BadRequest(f"message must be at most {MAX_MESSAGE_CHARS} characters")

    conversation_history = body.get('conversationHistory', [])
    if not isinstance(conversation_history, list):
        raise BadRequest("conversationHistory must be a list")
    for msg in conversation_history:
        if (not isinstance(msg, dict)
                or msg.get("role") not in ("user", "assistant")
                or not isinstance(msg.get("content"), str)
                or len(msg["content"]) > MAX_MESSAGE_CHARS):
            raise BadRequest("conversationHistory has an invalid message")

    # 新しいほうから MAX_HISTORY_MESSAGES 件だけ使う。
    # 会話はユーザーの発言から始める必要があるので、先頭の assistant は捨てる
    history = conversation_history[-MAX_HISTORY_MESSAGES:]
    while history and history[0]["role"] != "user":
        history = history[1:]

    return message, history


def lambda_handler(event, context):
    try:
        # コンテキストから実行リージョンを取得し、クライアントを初期化
        global bedrock_client, bedrock_region
        if not MODEL_ID.startswith("gemini-") and bedrock_client is None:
            bedrock_region = extract_region_from_arn(context.invoked_function_arn)
            # 再試行は 1 回まで（共有の Bedrock に切り替えるまでに、長く待たせないため）
            bedrock_client = boto3.client('bedrock-runtime', region_name=bedrock_region,
                                          config=Config(retries={"mode": "standard", "max_attempts": 2}))
            print(f"Initialized Bedrock client in region: {bedrock_region}")

        # event には、ログインのトークン（Authorization ヘッダー）やメールアドレスが
        # 含まれるため、ログにはそのまま書かない

        # リクエストボディの解析
        message, conversation_history = parse_request(event)

        print("Processing message:", message)
        print("Using model:", MODEL_ID)

        # 会話履歴を使用
        messages = conversation_history.copy()

        # ユーザーメッセージを追加
        messages.append({
            "role": "user",
            "content": message
        })

        if MODEL_ID.startswith("gemini-"):
            assistant_response = invoke_gemini(messages, context)
        else:
            assistant_response = invoke_nova(messages)

        # 画面へ返す役割名は従来どおりassistantとする。
        messages.append({"role": "assistant", "content": assistant_response})
        return make_response(200, {
            "success": True,
            "response": assistant_response,
            "conversationHistory": messages,
        })

    except BadRequest as error:
        print("Bad request:", str(error))
        return make_response(400, {"success": False, "error": str(error)})

    except GeminiError as error:
        print("Gemini error:", str(error))
        message = {
            429: "AIサービスの利用上限に達しました。少し待ってから再度お試しください。",
            503: "AIサービスが混み合っています。少し待ってから再度お試しください。",
            504: "回答に時間がかかっています。少し待ってから再度お試しください。",
        }.get(error.status_code, "AIサービスとの接続に失敗しました。")
        return make_response(error.status_code, {"success": False, "error": message})

    except Exception as error:
        # ARNなどの詳細を画面には返さない。
        print("Error:", str(error))
        return make_response(500, {"success": False, "error": "Internal server error"})


def invoke_nova(messages):
    # Nova Liteモデル用のリクエストペイロードを構築
    # 会話履歴を含める
    bedrock_messages = []
    for msg in messages:
        if msg["role"] == "user":
            bedrock_messages.append({
                "role": "user",
                "content": [{"text": msg["content"]}]
            })
        elif msg["role"] == "assistant":
            bedrock_messages.append({
                "role": "assistant",
                "content": [{"text": msg["content"]}]
            })

    # invoke_model用のリクエストペイロード
    request_payload = {
        "messages": bedrock_messages,
        "inferenceConfig": {
            "maxTokens": 512,
            "stopSequences": [],
            "temperature": 0.7,
            "topP": 0.9
        }
    }

    # ensure_ascii=False：日本語を \uXXXX ではなく、読める文字のままログに書く
    print("Calling Bedrock invoke_model API with payload:", json.dumps(request_payload, ensure_ascii=False))

    # invoke_model APIを呼び出し（自分のアカウントで使えないときは、共有の Bedrock を使う）
    response = invoke_bedrock(
        modelId=MODEL_ID,
        body=json.dumps(request_payload),
        contentType="application/json"
    )

    # レスポンスを解析
    response_body = json.loads(response['body'].read())
    print("Bedrock response:", json.dumps(response_body, default=str, ensure_ascii=False))

    # 応答の検証
    if not response_body.get('output') or not response_body['output'].get('message') or not response_body['output']['message'].get('content'):
        raise Exception("No response content from the model")

    return response_body['output']['message']['content'][0]['text']
