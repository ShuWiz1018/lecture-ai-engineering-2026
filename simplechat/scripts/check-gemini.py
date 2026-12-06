"""Geminiへの単発リクエスト確認。uv --env-fileでキーを読み込み、値は表示しない。"""
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def main():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        print("GEMINI_API_KEYがありません。リポジトリの.envを指定してください。", file=sys.stderr)
        return 1
    prompt = sys.argv[1] if len(sys.argv) > 1 else "桃太郎の話を3行で教えて"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"maxOutputTokens": 512, "temperature": 0.7, "topP": 0.9},
    }
    request = Request(
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
        method="POST",
    )
    try:
        with urlopen(request, timeout=20) as response:
            body = json.load(response)
    except HTTPError as error:
        print(f"Gemini API HTTP {error.code}（認証・利用枠・モデルを確認）", file=sys.stderr)
        error.close()
        return 1
    except (URLError, TimeoutError):
        print("Gemini APIへの接続失敗またはタイムアウト", file=sys.stderr)
        return 1
    candidates = body.get("candidates") or []
    parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
    text = "".join(p["text"] for p in parts if isinstance(p.get("text"), str) and not p.get("thought"))
    if not text.strip():
        print("回答テキストが返りませんでした。", file=sys.stderr)
        return 1
    print(text)
    print("modelVersion:", body.get("modelVersion", "not reported"))
    print("usageMetadata:", json.dumps(body.get("usageMetadata", {}), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
