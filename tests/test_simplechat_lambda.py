"""Geminiとの境界をモックし、AWS・Googleへ接続せずにLambdaの入出力を確認する。"""
import importlib.util
import io
import json
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
from urllib.error import HTTPError, URLError
from unittest.mock import Mock

import pytest


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setenv("MODEL_ID", "gemini-3.5-flash-lite")
    monkeypatch.setenv("GEMINI_API_KEY_SECRET_ARN", "test-secret-arn")
    # boto3はLambdaランタイム側の依存。講座のローカル環境へ追加せず、
    # SDKとの境界だけ差し替えて認証情報・ネットワークを利用しない。
    sdk = ModuleType("boto3")
    sdk.client = Mock(side_effect=AssertionError("Unexpected AWS call"))
    core = ModuleType("botocore")
    core.config = ModuleType("botocore.config")
    core.config.Config = lambda **kwargs: SimpleNamespace(**kwargs)
    core.exceptions = ModuleType("botocore.exceptions")
    core.exceptions.ClientError = type("ClientError", (Exception,), {})
    for name, value in {"boto3": sdk, "botocore": core,
                        "botocore.config": core.config,
                        "botocore.exceptions": core.exceptions}.items():
        monkeypatch.setitem(sys.modules, name, value)
    path = Path(__file__).resolve().parents[1] / "simplechat/lambda/index.py"
    spec = importlib.util.spec_from_file_location("simplechat_lambda_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.urlopen = Mock(side_effect=AssertionError("Unexpected HTTP call"))
    return module


@pytest.fixture
def context():
    return SimpleNamespace(
        invoked_function_arn="arn:aws:lambda:us-east-1:000000000000:function:test",
        get_remaining_time_in_millis=lambda: 30000,
    )


def event(history=None):
    return {"body": json.dumps({"message": "続きは？", "conversationHistory": history or []})}


def response_body():
    return {
        "candidates": [{"content": {"parts": [
            {"text": "表示しない思考", "thought": True},
            {"text": "回答", "thoughtSignature": "do-not-log-signature"},
            {"text": "です。"},
        ]}, "finishReason": "STOP"}],
        "usageMetadata": {"promptTokenCount": 5, "candidatesTokenCount": 8,
                          "thoughtsTokenCount": 1, "totalTokenCount": 14},
    }


def fake_response(body):
    return io.BytesIO(json.dumps(body, ensure_ascii=False).encode("utf-8"))


def test_gemini_converts_history_and_preserves_frontend_contract(app, context, capsys):
    secret = Mock()
    secret.get_secret_value.return_value = {"SecretString": "unit-test-only-key"}
    app.boto3.client = Mock(return_value=secret)
    app.urlopen = Mock(return_value=fake_response(response_body()))
    history = [{"role": "user", "content": "質問"}, {"role": "assistant", "content": "前の回答"}]
    result = app.lambda_handler(event(history), context)
    assert result["statusCode"] == 200
    body = json.loads(result["body"])
    assert body["response"] == "回答です。"
    assert body["conversationHistory"] == history + [
        {"role": "user", "content": "続きは？"}, {"role": "assistant", "content": "回答です。"},
    ]
    request = app.urlopen.call_args.args[0]
    payload = json.loads(request.data)
    assert [msg["role"] for msg in payload["contents"]] == ["user", "model", "user"]
    assert payload["contents"][1]["parts"] == [{"text": "前の回答"}]
    assert request.get_header("X-goog-api-key") == "unit-test-only-key"
    assert app.urlopen.call_args.kwargs["timeout"] == 20
    secret.get_secret_value.assert_called_once_with(SecretId="test-secret-arn")
    output = capsys.readouterr().out
    assert '"thoughtsTokenCount": 1' in output
    assert "unit-test-only-key" not in output
    assert "do-not-log-signature" not in output
    assert "表示しない思考" not in output


def test_secret_is_cached_between_requests(app, context):
    secret = Mock()
    secret.get_secret_value.return_value = {"SecretString": "unit-test-only-key"}
    app.boto3.client = Mock(return_value=secret)
    app.urlopen = Mock(side_effect=lambda *args, **kwargs: fake_response(response_body()))
    assert app.lambda_handler(event(), context)["statusCode"] == 200
    assert app.lambda_handler(event(), context)["statusCode"] == 200
    assert secret.get_secret_value.call_count == 1


def test_invalid_input_does_not_fetch_secret(app, context):
    result = app.lambda_handler({"body": '{"message": ""}'}, context)
    assert result["statusCode"] == 400
    app.boto3.client.assert_not_called()
    app.urlopen.assert_not_called()


@pytest.mark.parametrize("upstream_status,expected", [(429, 429), (503, 503), (403, 502)])
def test_api_errors_do_not_expose_raw_error_body(app, context, capsys, upstream_status, expected):
    app.gemini_api_key = "unit-test-only-key"
    app.urlopen = Mock(side_effect=HTTPError(
        "https://example.invalid", upstream_status, "upstream-error", {},
        io.BytesIO(b"unit-test-only-key must not be logged"),
    ))
    result = app.lambda_handler(event(), context)
    assert result["statusCode"] == expected
    output = capsys.readouterr().out
    assert f"HTTP {upstream_status}" in output
    assert "unit-test-only-key" not in output + result["body"]


@pytest.mark.parametrize("body", [
    {"promptFeedback": {"blockReason": "SAFETY"}},
    {"candidates": [{"finishReason": "SAFETY"}]},
    {"candidates": [{"content": {"parts": [{"text": "hidden", "thought": True}]}}]},
])
def test_missing_or_thought_only_answer_is_not_success(app, context, body):
    app.gemini_api_key = "unit-test-only-key"
    app.urlopen = Mock(return_value=fake_response(body))
    assert app.lambda_handler(event(), context)["statusCode"] == 502


@pytest.mark.parametrize("failure,expected", [(TimeoutError(), 504), (URLError("unavailable"), 502)])
def test_connection_failures_are_reported(app, context, failure, expected):
    app.gemini_api_key = "unit-test-only-key"
    app.urlopen = Mock(side_effect=failure)
    assert app.lambda_handler(event(), context)["statusCode"] == expected


def test_nova_route_still_uses_bedrock(app, context):
    app.MODEL_ID = "us.amazon.nova-lite-v1:0"
    client = Mock()
    client.invoke_model.return_value = {"body": fake_response({
        "output": {"message": {"content": [{"text": "Novaの回答"}]}}
    })}
    app.boto3.client = Mock(return_value=client)
    result = app.lambda_handler(event(), context)
    assert result["statusCode"] == 200
    assert json.loads(result["body"])["response"] == "Novaの回答"
    assert client.invoke_model.call_args.kwargs["modelId"] == app.MODEL_ID
    app.boto3.client.assert_called_once()
    assert app.boto3.client.call_args.args[0] == "bedrock-runtime"
    app.urlopen.assert_not_called()
