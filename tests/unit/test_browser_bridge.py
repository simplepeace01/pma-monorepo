import json
from pathlib import Path

from fastapi import HTTPException

from apps.api.app.main import (
    BrowserInspection,
    _require_browser_bridge,
    browser_bridge_health,
    browser_bridge_inspect,
)


def test_browser_bridge_requires_configured_token(monkeypatch):
    monkeypatch.delenv("PMA_BROWSER_BRIDGE_TOKEN", raising=False)
    try:
        _require_browser_bridge("Bearer any-token")
    except HTTPException as exc:
        assert exc.status_code == 503
    else:
        raise AssertionError("Bridge must be disabled without a configured token")


def test_browser_bridge_rejects_wrong_token(monkeypatch):
    monkeypatch.setenv("PMA_BROWSER_BRIDGE_TOKEN", "a" * 64)
    try:
        _require_browser_bridge("Bearer " + "b" * 64)
    except HTTPException as exc:
        assert exc.status_code == 401
    else:
        raise AssertionError("Wrong bridge token must be rejected")


def test_browser_bridge_accepts_matching_token(monkeypatch):
    token = "a" * 64
    monkeypatch.setenv("PMA_BROWSER_BRIDGE_TOKEN", token)
    _require_browser_bridge("Bearer " + token)
    assert browser_bridge_health("Bearer " + token)["bridge"] == "ready"


def test_browser_inspection_is_acknowledged_without_persisting(monkeypatch):
    token = "a" * 64
    monkeypatch.setenv("PMA_BROWSER_BRIDGE_TOKEN", token)
    payload = BrowserInspection(
        url="https://example.com",
        title="Example",
        webmcp_available=True,
        tools=[{"name": "search", "description": "Search page", "inputSchema": {"type": "object"}}],
        editable_fields=[{"tag": "textarea", "label": "Post text", "placeholder": "Write something"}],
    )
    result = browser_bridge_inspect(payload, "Bearer " + token)
    assert result == {
        "ok": True, "accepted": True, "webmcp_available": True,
        "tool_count": 1, "editable_field_count": 1,
    }


def test_browser_inspection_rejects_non_secure_remote_urls(monkeypatch):
    token = "a" * 64
    monkeypatch.setenv("PMA_BROWSER_BRIDGE_TOKEN", token)
    payload = BrowserInspection(url="http://example.com", title="Example")
    try:
        browser_bridge_inspect(payload, "Bearer " + token)
    except HTTPException as exc:
        assert exc.status_code == 422
    else:
        raise AssertionError("Remote HTTP pages must be rejected")


def test_extension_uses_active_tab_and_no_broad_site_permissions():
    root = Path("apps/browser-extension")
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    assert "activeTab" in manifest["permissions"]
    assert "scripting" in manifest["permissions"]
    assert all("://" not in permission or "127.0.0.1" in permission or "localhost" in permission
               for permission in manifest["host_permissions"])
    popup = (root / "popup.js").read_text(encoding="utf-8")
    assert 'world: "MAIN"' in popup
    assert "location.origin" in popup
    assert "location.href" not in popup


def test_extension_fallback_is_explicit_and_never_submits():
    popup = (Path("apps/browser-extension") / "popup.js").read_text(encoding="utf-8")
    assert 'id="fillDraft"' in (Path("apps/browser-extension") / "popup.html").read_text(encoding="utf-8")
    assert "Insert draft into selected field" in (Path("apps/browser-extension") / "popup.html").read_text(encoding="utf-8")
    assert "PMA will insert your text there, but will never press Publish, Post, Send, or Submit." in (Path("apps/browser-extension") / "popup.html").read_text(encoding="utf-8")
    assert "target.click(" not in popup
    assert "form.submit(" not in popup
    assert "location.href" not in popup
    assert "target.value" in popup
    assert "target.textContent = text" in popup
    assert 'world: "MAIN"' in popup
    assert "activeTab" in (Path("apps/browser-extension") / "manifest.json").read_text(encoding="utf-8")


def test_extension_has_platform_adaptive_shadow_dom_inspection():
    popup = (Path("apps/browser-extension") / "popup.js").read_text(encoding="utf-8")
    assert "deepQuerySelectorAll" in popup
    assert "element.shadowRoot" in popup
    assert 'location.hostname.endsWith(".tiktok.com")' in popup
    assert "data-placeholder" in popup
    assert 'document.execCommand("insertText", false, text)' in popup
    # The existing generic contenteditable insertion path remains for X and other sites.
    assert 'target.textContent = text' in popup
    assert "closed shadow roots" in (Path("apps/browser-extension/README.md")).read_text(encoding="utf-8")
