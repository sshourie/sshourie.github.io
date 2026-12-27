# Suraj Shourie — Portfolio Website (`sshourie.github.io`)

Personal Data Science & Machine Learning portfolio hosted on GitHub Pages at **[sshourie.github.io](https://sshourie.github.io/)**, built with Jekyll.

## Highlights

- **Responsive Light & Dark Theme**: Clean profile page with optimized headshot, equal-height employer showcase (WebstaurantStore, BBDO, Goldman Sachs, Linedata, Deloitte), and flex-wrapped skill badges.
- **Featured DS/ML Case Studies (`/projects/`)**: Public-safe architectural summaries of recent search/recommendations, Bayesian geo-experimentation, and customer analytics work alongside Georgia Tech and open-source projects.
- **Inline + Downloadable Resume (`/cv/`)**: Embeds the US Letter 1-page PDF (`assets/pdf/Suraj_Shourie_Resume.pdf`) with a prominent open/download button and mobile fallback.
- **Privacy-First Analytics & SEO**: Configured with free, cookie-free **Cloudflare Web Analytics** (`_config.yml`), Open Graph, and Schema.org metadata.
- **Automated Verification (`scripts/`)**: Static link/asset/SEO/typo auditor plus a 30-combination headless Chrome check across Desktop, Tablet, and Mobile in Light and Dark modes.

## Repository Structure

```text
.
├── _config.yml                # Site metadata, theme toggles, SEO, Cloudflare Web Analytics config
├── _pages/                    # Top-level routes: about.md (/), projects.md, repositories.md, cv.md
├── _projects/                 # Portfolio & work case-study markdown pages
├── _layouts/ & _includes/     # Jekyll HTML templates (about, cv, figure, analytics, scripts)
├── _sass/_custom.scss         # Custom typography, flex skill pills, employer grid, dark-mode styles
├── _data/repositories.yml     # GitHub repositories shown on /repositories/
├── assets/                    # Optimized headshot, employer & project images, Resume PDF
├── docs/                      # Setup guides (e.g., cloudflare-analytics-setup.md)
├── scripts/                   # Automated audits: verify_site.py & verify_browser.py
├── .github/workflows/         # GitHub Actions build & deploy to gh-pages
└── HANDOFF.md                 # Context & invariants for future AI coding agents
```

## Local Setup & Usage

Requires **Ruby 3.2+**, **Bundler**, **ImageMagick** (for responsive WebP generation), and **Python 3.12+** (for verification scripts):

```bash
# Install Ruby gems
bundle install

# Serve locally with live reload (http://localhost:4000)
bundle exec jekyll serve

# Production build (outputs to _site/)
JEKYLL_ENV=production bundle exec jekyll build
```

## Verification Suite

Run both automated gates after making edits:

```bash
# 1. Static HTML, local links/assets, SEO/OG, typo, and Cloudflare conditional checks
python3 scripts/verify_site.py --site-dir _site

# 2. Headless Chrome checks across 30 route x viewport x theme combinations
#    (0 console errors, 0 local 404s, 0px horizontal overflow, 0 pill overlaps, 0 broken images)
python3 scripts/verify_browser.py --site-dir _site
```

## Common Maintenance Tasks

- **Activate Cloudflare Web Analytics**: Follow [`docs/cloudflare-analytics-setup.md`](docs/cloudflare-analytics-setup.md) and paste your 32-character token into `cloudflare_analytics_token` in `_config.yml`.
- **Update Resume PDF**: Replace `assets/pdf/Suraj_Shourie_Resume.pdf` (synced from `sshourie/personal/CV/main.pdf`).
- **Deploy**: Pushing or merging to `master` automatically triggers `.github/workflows/deploy.yml` to build and publish `_site/` to GitHub Pages.
- **Agent Handoff**: See [`HANDOFF.md`](HANDOFF.md) for architecture notes and solved gotchas.
