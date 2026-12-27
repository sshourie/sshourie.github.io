#!/usr/bin/env python3
"""Static HTML, asset, SEO, and Cloudflare Analytics verification for _site/."""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlparse

from bs4 import BeautifulSoup

REPO_ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = REPO_ROOT / "_site"

FORBIDDEN_STRINGS = [
    "Albert Einstein",
    "al-folio",
    "Seior",
    "soultions",
    "managment",
    "coloration",
    "scrapped",
    "repsonses",
    "hundered",
    "DiscoverWeeekly",
]


def resolve_local_path(url_str: str, current_html: Path, site_dir: Path) -> Path | None:
    """Resolve an internal URL (root-relative or page-relative) to a path in _site."""
    if not url_str:
        return None
    url_str = url_str.strip()
    if url_str.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
        return None

    parsed = urlparse(url_str)
    if parsed.scheme in ("http", "https"):
        # Skip external URLs; also check our own site domain only if pointing to local assets
        if parsed.netloc not in ("sshourie.github.io", "localhost", "127.0.0.1"):
            return None
        # Note: external GitHub Pages sub-repos like /Folium_map/ live in separate repos
        if parsed.path.startswith("/Folium_map"):
            return None
        path_part = unquote(parsed.path)
    elif parsed.scheme:
        return None
    else:
        path_part = unquote(parsed.path)

    if not path_part:
        return None

    if path_part.startswith("/"):
        candidate = site_dir / path_part.lstrip("/")
    else:
        candidate = (current_html.parent / path_part).resolve()

    if candidate.is_dir():
        return candidate / "index.html"
    if candidate.exists():
        return candidate
    if (candidate.with_suffix(".html")).exists():
        return candidate.with_suffix(".html")
    if (candidate / "index.html").exists():
        return candidate / "index.html"
    return candidate


def check_site(site_dir: Path) -> list[str]:
    errors: list[str] = []
    if not site_dir.exists():
        return [f"Built site directory does not exist: {site_dir}"]

    html_files = sorted(site_dir.rglob("*.html"))
    if not html_files:
        return ["No HTML files found in _site/"]

    checked_links = 0
    checked_pages = 0
    cf_active = _cloudflare_enabled_in_config()

    for html_path in html_files:
        rel_page = html_path.relative_to(site_dir)
        raw_html = html_path.read_text(encoding="utf-8", errors="replace")
        soup = BeautifulSoup(raw_html, "html.parser")
        checked_pages += 1

        # 1. Forbidden strings check (case-sensitive for typos/names, case-insensitive for al-folio/Albert Einstein)
        for token in FORBIDDEN_STRINGS:
            flags = re.IGNORECASE if token in ("Albert Einstein", "al-folio", "DiscoverWeeekly") else 0
            if re.search(re.escape(token), raw_html, flags):
                errors.append(f"[FORBIDDEN STRING] '{token}' found in {rel_page}")

        # 2. Check SEO / metadata tags on full HTML documents
        if soup.find("html") and soup.find("head"):
            title_tag = soup.find("title")
            if not title_tag or not title_tag.get_text(strip=True):
                errors.append(f"[SEO] Missing or empty <title> in {rel_page}")

            desc_tag = soup.find("meta", attrs={"name": "description"})
            if not desc_tag or not (desc_tag.get("content") or "").strip():
                errors.append(f"[SEO] Missing or empty <meta name='description'> in {rel_page}")

            for og_prop in ("og:title", "og:description", "og:image", "og:url"):
                og_tag = soup.find("meta", attrs={"property": og_prop})
                if not og_tag or not (og_tag.get("content") or "").strip():
                    errors.append(f"[SEO] Missing or empty <meta property='{og_prop}'> in {rel_page}")

        # 3. Valid HTML5 <picture> nesting: no <a> inside <picture>
        for pic in soup.find_all("picture"):
            if pic.find("a") is not None:
                errors.append(f"[HTML5] Invalid <a> nested inside <picture> in {rel_page}")

        # 4. Internal links & assets (href, src, data, srcset)
        attr_pairs = [
            ("a", "href"),
            ("link", "href"),
            ("img", "src"),
            ("script", "src"),
            ("source", "src"),
            ("object", "data"),
            ("iframe", "src"),
        ]
        for tag_name, attr in attr_pairs:
            for tag in soup.find_all(tag_name):
                val = tag.get(attr)
                if not val:
                    continue
                target = resolve_local_path(val, html_path, site_dir)
                if target is None:
                    continue
                checked_links += 1
                if not target.exists():
                    errors.append(f"[BROKEN LINK] {rel_page}: <{tag_name} {attr}='{val}'> -> missing {target.relative_to(site_dir) if target.is_relative_to(site_dir) else target}")

        for tag in soup.find_all(["source", "img"]):
            srcset = tag.get("srcset")
            if not srcset:
                continue
            for part in srcset.split(","):
                url_part = part.strip().split(" ")[0]
                target = resolve_local_path(url_part, html_path, site_dir)
                if target is None:
                    continue
                checked_links += 1
                if not target.exists():
                    errors.append(f"[BROKEN SRCSET] {rel_page}: srcset='{url_part}' -> missing")

        # 5. Verify Cloudflare beacon matches _config.yml state (present iff enabled + non-empty token)
        if soup.find("html") and soup.find("body"):
            has_beacon = "static.cloudflareinsights.com/beacon.min.js" in raw_html
            if cf_active and not has_beacon:
                errors.append(f"[ANALYTICS] Cloudflare beacon missing when token is configured ({rel_page})")
            elif not cf_active and has_beacon:
                errors.append(f"[ANALYTICS] Cloudflare beacon should not render when token is empty ({rel_page})")

    # 6. Required files exist in _site
    required_files = [
        "index.html",
        "projects/index.html",
        "repositories/index.html",
        "cv/index.html",
        "projects/Search_and_Recommendations/index.html",
        "projects/Marketing_Experimentation_and_Pricing/index.html",
        "projects/Customer_Analytics_and_Forecasting/index.html",
        "assets/img/headshot.jpg",
        "assets/img/WebstaurantStore.png",
        "assets/img/work_search_recs.png",
        "assets/img/work_experimentation_pricing.png",
        "assets/img/work_customer_forecasting.png",
        "assets/pdf/Suraj_Shourie_Resume.pdf",
    ]
    for req in required_files:
        if not (site_dir / req).exists():
            errors.append(f"[MISSING REQUIRED FILE] _site/{req}")

    print(f"Static checks: scanned {checked_pages} HTML pages, verified {checked_links} local links/assets.")
    return errors


def _cloudflare_enabled_in_config() -> bool:
    import yaml

    cfg = yaml.safe_load((REPO_ROOT / "_config.yml").read_text(encoding="utf-8")) or {}
    return bool(cfg.get("enable_cloudflare_analytics")) and bool(str(cfg.get("cloudflare_analytics_token") or "").strip())


def check_cloudflare_conditional_render() -> list[str]:
    """Verify Cloudflare Web Analytics omits beacon when empty and renders cleanly when token is set."""
    errors: list[str] = []
    dummy_token = "cf_verify_dummy_token_1234567890"
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        for label, tok, expect_present in (("empty", "", False), ("populated", dummy_token, True)):
            override_cfg = tmp_path / f"cf_{label}.yml"
            override_cfg.write_text(
                f'enable_cloudflare_analytics: true\ncloudflare_analytics_token: "{tok}"\nimagemagick:\n  enabled: false\n',
                encoding="utf-8",
            )
            dest_dir = tmp_path / f"_site_cf_{label}"
            cmd = [
                "bundle",
                "exec",
                "jekyll",
                "build",
                "--config",
                f"_config.yml,{override_cfg}",
                "--destination",
                str(dest_dir),
            ]
            env = os.environ.copy()
            env["JEKYLL_ENV"] = "production"
            proc = subprocess.run(cmd, cwd=REPO_ROOT, env=env, capture_output=True, text=True)
            if proc.returncode != 0:
                errors.append(f"[ANALYTICS TEST] Temp Jekyll build ({label}) failed: {proc.stderr[-500:]}")
                return errors

            index_html = (dest_dir / "index.html").read_text(encoding="utf-8", errors="replace")
            has_beacon = "https://static.cloudflareinsights.com/beacon.min.js" in index_html
            if expect_present and not has_beacon:
                errors.append("[ANALYTICS TEST] Cloudflare beacon script URL not rendered when token is set")
            if expect_present and dummy_token not in index_html:
                errors.append("[ANALYTICS TEST] Cloudflare token not injected into data-cf-beacon when token is set")
            if not expect_present and has_beacon:
                errors.append("[ANALYTICS TEST] Cloudflare beacon rendered despite empty token")
        if not errors:
            print("Cloudflare Web Analytics conditional render check: PASS (omitted when empty, rendered cleanly when token set).")
    return errors


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Static HTML, asset, SEO, and analytics verification for _site/.")
    parser.add_argument("--site-dir", type=Path, default=SITE_DIR, help="Path to built _site directory")
    args = parser.parse_args(argv)

    errors = check_site(args.site_dir.resolve())
    errors.extend(check_cloudflare_conditional_render())
    if errors:
        print("\nFAILURES DETECTED:")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("\nALL STATIC SITE CHECKS PASSED (0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
