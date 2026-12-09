"""
Unit tests for HUMMBL Space 3D Manifold & Terrain Kernel static SPA and Cloudflare Pages package.
Validates zero external runtime dependencies, strict CSP headers, DOM-safe assets,
JSON CDN schema generation, and Cloudflare Pages compatibility.
"""

import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = REPO_ROOT / "public"
API_DIR = PUBLIC_DIR / "api"


def test_html_exists_and_valid():
    """Verify public/index.html exists and is properly structured."""
    index_html = PUBLIC_DIR / "index.html"
    assert index_html.exists(), "public/index.html must exist"
    content = index_html.read_text(encoding="utf-8")
    assert len(content) > 5000, "public/index.html should have substantial content"
    assert "<!doctype html>" in content.lower()
    assert '<html lang="en">' in content
    assert "HUMMBL Space" in content
    assert "3D Manifold &amp; Field Viewer" in content
    assert "Coordinate Axes &amp; Math" in content
    assert "Mark Projector &amp; Calculator" in content
    assert "Observed Marks Catalog" in content
    assert "CDN Endpoints &amp; Schemas" in content
    assert 'href="#main-content"' in content
    assert 'role="tablist"' in content
    assert 'role="tabpanel"' in content
    for family in ("perspective", "inversion", "composition", "decomposition", "recursion", "systems"):
        assert f'for="rng-{family}"' in content, f"Missing slider label for rng-{family}"


def test_strict_csp_no_inline_code_or_styles():
    """Verify index.html and 404.html externalize CSS/JS with zero inline handlers or styles."""
    for name in ("index.html", "404.html"):
        html_text = (PUBLIC_DIR / name).read_text(encoding="utf-8")
        assert "<style" not in html_text.lower(), f"{name} must not contain inline <style>"
        assert not re.search(r'\son[a-z]+\s*=', html_text, re.IGNORECASE), (
            f"{name} must not contain inline event handlers"
        )
        assert not re.search(r'\sstyle\s*=', html_text, re.IGNORECASE), (
            f"{name} must not contain inline style attributes"
        )
        executable_scripts = [
            m
            for m in re.finditer(r"<script([^>]*)>(.*?)</script>", html_text, re.DOTALL | re.IGNORECASE)
            if 'type="application/json"' not in m.group(1).lower() and m.group(2).strip()
        ]
        assert not executable_scripts, f"{name} must not contain inline executable scripts"

    not_found = (PUBLIC_DIR / "404.html").read_text(encoding="utf-8")
    assert 'content="noindex, follow"' in not_found

    styles = (PUBLIC_DIR / "styles.css").read_text(encoding="utf-8")
    assert "color-scheme: light;" in styles
    assert ":focus-visible" in styles
    assert "prefers-reduced-motion" in styles

    app_js = (PUBLIC_DIR / "app.js").read_text(encoding="utf-8")
    assert "innerHTML" not in app_js, "app.js must use safe DOM builders, never innerHTML"
    assert "event.target" not in app_js, "app.js must not rely on implicit global event.target"
    assert "alert(" not in app_js, "app.js must not use blocking alert() dialogs"


def test_cloudflare_pages_headers():
    """Verify public/_headers enforces strict CSP, HSTS, COOP/CORP, and single-valued caching."""
    headers_path = PUBLIC_DIR / "_headers"
    assert headers_path.exists(), "public/_headers must exist"
    headers = headers_path.read_text(encoding="utf-8")
    assert "unsafe-inline" not in headers
    assert "script-src 'self'" in headers
    assert "style-src 'self'" in headers
    assert "Strict-Transport-Security:" in headers
    assert "X-Frame-Options: DENY" in headers
    assert "X-Content-Type-Options: nosniff" in headers
    assert "Cross-Origin-Opener-Policy: same-origin" in headers
    assert "Cross-Origin-Resource-Policy: same-origin" in headers
    assert "no-transform" in headers
    assert "! Cache-Control" in headers
    assert "! Cross-Origin-Resource-Policy" in headers
    assert "X-Robots-Tag: noindex, follow" in headers


def test_zero_external_dependencies():
    """Verify zero external third-party script or style dependencies."""
    index_html = PUBLIC_DIR / "index.html"
    content = index_html.read_text(encoding="utf-8")

    external_scripts = re.findall(
        r'<script[^>]+src=["\'](http[s]?://[^"\']+)["\']', content, re.IGNORECASE
    )
    external_styles = re.findall(
        r'<link[^>]+rel=["\']stylesheet["\'][^>]+href=["\'](http[s]?://[^"\']+)["\']',
        content,
        re.IGNORECASE,
    )
    external_styles += re.findall(
        r'<link[^>]+href=["\'](http[s]?://[^"\']+)["\'][^>]+rel=["\']stylesheet["\']',
        content,
        re.IGNORECASE,
    )

    assert len(external_scripts) == 0, f"Found external scripts: {external_scripts}"
    assert len(external_styles) == 0, f"Found external styles: {external_styles}"


def test_api_json_artifacts():
    """Verify that all required API JSON files are generated and valid."""
    required_files = [
        "space_axes.json",
        "observed_marks.json",
        "terrain_math.json",
        "space_schema.json",
    ]
    for filename in required_files:
        filepath = API_DIR / filename
        assert filepath.exists(), f"Missing API artifact: {filename}"
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            assert data is not None, f"JSON artifact {filename} is empty or invalid"

    with open(API_DIR / "observed_marks.json", "r", encoding="utf-8") as f:
        marks = json.load(f)
        assert len(marks) == 4, f"Expected 4 observed marks, found {len(marks)}"


def test_wrangler_configuration():
    """Verify wrangler.toml configuration for Cloudflare Pages."""
    wrangler_file = REPO_ROOT / "wrangler.toml"
    assert wrangler_file.exists(), "wrangler.toml must exist"
    content = wrangler_file.read_text(encoding="utf-8")
    assert 'name = "hummbl-space"' in content
    assert 'pages_build_output_dir = "public"' in content
    assert 'compatibility_date = "2026-09-05"' in content


def test_deploy_workflow():
    """Verify GitHub Actions deployment workflow exists."""
    workflow_file = REPO_ROOT / ".github" / "workflows" / "deploy-pages.yml"
    assert workflow_file.exists(), "deploy-pages.yml workflow must exist"
    content = workflow_file.read_text(encoding="utf-8")
    assert "wrangler" in content or "cloudflare/pages-action" in content
    assert "public" in content
