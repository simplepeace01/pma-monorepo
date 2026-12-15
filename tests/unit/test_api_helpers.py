import json

from apps.api.app.main import configs, parse_json


def test_provider_config_lists_all_five_when_keys_exist(monkeypatch):
    names = ("GEMINI", "GROQ", "OPENROUTER", "OPENAI", "PERPLEXITY")
    for name in names:
        monkeypatch.setenv(f"{name}_API_KEYS", f"{name.lower()}-test-key")
    monkeypatch.setenv("AI_PROVIDER_ORDER", "gemini,groq,openrouter,openai,perplexity")
    assert [item["name"] for item in configs()] == ["gemini", "groq", "openrouter", "openai", "perplexity"]


def test_provider_config_skips_unconfigured_providers(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER_ORDER", "groq,openai,gemini")
    monkeypatch.setenv("GROQ_API_KEYS", "g1,g2")
    monkeypatch.setenv("OPENAI_API_KEYS", "")
    monkeypatch.setenv("GEMINI_API_KEYS", "gk")
    configured = configs()
    assert [item["name"] for item in configured] == ["groq", "gemini"]
    assert configured[0]["keys"] == ["g1", "g2"]


def test_parse_json_accepts_fenced_json():
    payload = {"topic":"Test", "content_angle":"Angle", "x_posts":["one"], "facebook_post":"post", "tiktok_script":{}, "hooks":[], "discussion_questions":[], "caveats":[]}
    assert parse_json("```json\n" + json.dumps(payload) + "\n```") == payload


def test_parse_json_rejects_missing_required_fields():
    try:
        parse_json('{"topic":"missing rest"}')
    except ValueError as exc:
        assert "Invalid content schema" in str(exc)
    else:
        raise AssertionError("Invalid content schema should be rejected")
