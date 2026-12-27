# Agent Handoff — `sshourie/sshourie.github.io`

Concise operational brief for any future AI coding agent resuming work in this repository.

## 1. Objective & Current State

- **Goal**: Maintain and evolve Suraj Shourie's Jekyll portfolio site (`https://sshourie.github.io/`) with clean responsive design, accurate DS/ML stories, cookie-free analytics, and automated regression checks.
- **Active Branch / PR**: `feat/site-polish-and-analytics` → PR #2 on `sshourie/sshourie.github.io` (base `master`).
- **What Is Complete & Verified**:
  - Fixed broken `/cv/` PDF embed (synced US Letter `assets/pdf/Suraj_Shourie_Resume.pdf` from `sshourie/personal/CV/main.pdf`, added Download/Open button + mobile fallback).
  - Fixed broken assets/typos (`Spotify_Playlist.md` image, removed missing `background.png` 404, fixed `about.md` & project typos, deduplicated `_data/repositories.yml`).
  - Security & HTML5 fixes: removed deprecated/compromised `polyfill.io` in `_includes/scripts/mathjax.html`, fixed `<picture><a>` nesting and WebP extension guard in `_includes/figure.html`.
  - Optimized headshot (`assets/img/headshot.jpg`, 800×1200, 81.2 KB), added Wikimedia WebstaurantStore logo in uniform `.employer-grid`, rebuilt `.skill_btn` with flex wrapping, added 3 public-safe `work` case studies (`Search_and_Recommendations.md`, `Marketing_Experimentation_and_Pricing.md`, `Customer_Analytics_and_Forecasting.md`), and removed leftover demo posts/pages/media.
  - Wired Cloudflare Web Analytics (`_config.yml`, `_includes/scripts/analytics.html`, `docs/cloudflare-analytics-setup.md`).
  - Added automated verification scripts (`scripts/verify_site.py`, `scripts/verify_browser.py`) — all 18 pages, 384 local links/assets, and 30 route × viewport × theme checks pass.
- **Pending Next Work**:
  - Paste Suraj's 32-character Cloudflare Web Analytics token into `cloudflare_analytics_token` in `_config.yml` and re-verify beacon output.
  - Optional: replace external third-party Vercel card SVGs on `/repositories/` with native cards (see Gotchas).

## 2. Start-Here Verification Protocol (Run Before Editing)

Never assume this handoff is newer than the current checkout. Verify live state first:

```bash
git status && git log -n 5 --oneline
JEKYLL_ENV=production bundle exec jekyll build
python3 scripts/verify_site.py --site-dir _site
```

Before pushing any layout, CSS, or asset change, also run `python3 scripts/verify_browser.py --site-dir _site` and visually inspect updated screenshots.

## 3. Non-Negotiable Invariants ("Do-Not-Break")

1. **Zero Public Exposure of Internal Docs**: Keep `README.md`, `HANDOFF.md`, `docs`, and `scripts` in `_config.yml`'s `exclude:` list so they are never published into `_site/`.
2. **Public-Safe Content Only**: All work case studies under `_projects/` must use only facts already public on Suraj's verified CV (`sshourie/personal/source-material/` where `public_safe: true`)—never proprietary schemas or internal data.
3. **Dark-Mode Legibility**: Employer logos (including dark-text logos) sit inside light-surface `.employer-card` tiles so they remain readable in both Light and Dark themes.
4. **Cloudflare Empty-Token Guard**: `_includes/scripts/analytics.html` must omit `beacon.min.js` whenever `cloudflare_analytics_token` is empty (`""`) so there are zero broken analytics requests.
5. **URL-Safe Resume Filename**: Keep `assets/pdf/Suraj_Shourie_Resume.pdf` (no spaces) and keep `_pages/cv.md` `cv_pdf` and `<object data=...>` synchronized.
6. **Valid `<picture>` & Responsive WebP**: In `_includes/figure.html`, `<a>` must wrap `<picture>` (never nested inside), and WebP `<source>` tags must only emit for convertible raster formats (`.jpg`, `.jpeg`, `.png`, `.tiff`)—never `.webp` or `.svg`.

## 4. Key Files & Responsibilities

| Path | Responsibility |
|---|---|
| `_config.yml` | Site metadata, SEO/OG, Cloudflare Web Analytics toggle & token, excludes |
| `_pages/about.md` & `_layouts/about.html` | Landing bio, headshot, `.employer-grid`, categorized flex skill pills |
| `_pages/cv.md` & `assets/pdf/Suraj_Shourie_Resume.pdf` | Inline PDF viewer + mobile fallback download button |
| `_projects/*.md` | Work case studies and academic/personal projects |
| `_sass/_custom.scss` | Responsive layout, flex skill pills, employer grid, Light/Dark styling |
| `_includes/scripts/analytics.html` | Conditional Cloudflare Web Analytics (plus GA4/Cronitor) snippet |
| `.github/workflows/deploy.yml` | CI build (Ruby 3.2.2 + ImageMagick) and GitHub Pages deployment |
| `scripts/verify_site.py` | Static HTML, local link/asset, SEO, forbidden-string, and analytics gate |
| `scripts/verify_browser.py` | Headless Chrome 30-combo viewport/theme/overflow/overlap/console gate |

## 5. Solved Gotchas (Do Not Reintroduce)

- **`polyfill.io` removed**: Do not re-add `polyfill.io` to `_includes/scripts/mathjax.html` (compromised domain).
- **Icon fonts vs typography**: Never apply `font-family: ... !important` globally to `span` or `i` in `_sass/_custom.scss`—it breaks FontAwesome/Academicons icons.
- **ImageMagick in CI**: `imagemagick.enabled: true` in `_config.yml` requires `sudo apt-get install -y imagemagick` in `.github/workflows/deploy.yml`.
- **Forbidden strings gate**: `scripts/verify_site.py` fails the build if template leftovers or past typos appear in `_site/` HTML.
- **Third-party `/repositories/` SVGs**: `github-readme-stats.vercel.app` and `github-profile-trophy.vercel.app` intermittently return HTTP 503/402 upstream; `verify_browser.py` logs external failures as non-blocking notes while failing strictly on any local error.

## 6. Next Actions

1. Once Suraj shares the Cloudflare Web Analytics token, set `cloudflare_analytics_token` in `_config.yml`, re-run `JEKYLL_ENV=production bundle exec jekyll build` + `python3 scripts/verify_site.py --site-dir _site`, commit, and push to PR #2.
2. Update this `HANDOFF.md` after merging PR #2 or adding new site sections.
