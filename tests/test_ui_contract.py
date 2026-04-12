from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
INDEX_HTML = REPO_ROOT / "index.html"
APP_JS = REPO_ROOT / "app.js"


def test_index_uses_local_assets_only():
    content = INDEX_HTML.read_text(encoding="utf-8")

    assert "cdn.jsdelivr.net" not in content
    assert 'src="app.js"' in content
    assert 'src="data/collapsar_results.js"' in content
    assert 'href="styles.css"' in content
    assert 'id="collapseChart"' in content


def test_app_js_has_no_chartjs_dependency():
    content = APP_JS.read_text(encoding="utf-8")

    assert "new Chart(" not in content
    assert "chartRoot" in content
    assert "getEmbeddedPayload" in content
