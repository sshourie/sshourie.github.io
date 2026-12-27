# Setting Up Cloudflare Web Analytics

This site comes pre-wired for **Cloudflare Web Analytics** — a free, privacy-first, cookie-free analytics service that works directly on GitHub Pages without requiring Cloudflare DNS or a cookie banner.

Follow these quick steps to activate it:

## 1. Create a Free Cloudflare Account (if you don't have one)
1. Go to [https://dash.cloudflare.com/sign-up](https://dash.cloudflare.com/sign-up) and sign up for a free account (no credit card required).

## 2. Add Your Site in Cloudflare Web Analytics
1. In the left sidebar of the Cloudflare Dashboard, open **Analytics & Logs** → **Web Analytics**.
2. Click **Add a site**.
3. Enter your site hostname: `sshourie.github.io` (without `https://`).
4. Click **Done** / **Next**.

## 3. Copy Your Site Token
Cloudflare will show you an HTML snippet that looks like this:

```html
<!-- Cloudflare Web Analytics -->
<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "YOUR_32_CHAR_TOKEN_HERE"}'></script>
<!-- End Cloudflare Web Analytics -->
```

Copy **only the token string** inside `"token": "..."` (for example: `a1b2c3d4e5f6...`).

## 4. Paste the Token into `_config.yml`
Open `_config.yml` in this repository and find the Cloudflare Web Analytics section:

```yaml
enable_cloudflare_analytics: true
cloudflare_analytics_token: "" # Paste your Cloudflare Web Analytics site token here
```

Paste your copied token between the quotes:

```yaml
enable_cloudflare_analytics: true
cloudflare_analytics_token: "YOUR_32_CHAR_TOKEN_HERE"
```

## 5. Commit, Push, and Verify
1. Commit and push the updated `_config.yml` to your default branch so GitHub Actions rebuilds and deploys the site.
2. Visit `https://sshourie.github.io` in your browser (with any ad-blocker briefly paused if testing locally).
3. Open **DevTools → Network** and confirm a request to `beacon.min.js` / `cloudflareinsights.com` returns HTTP `200`.
4. Within a few minutes, view pageviews, referrers, countries, and Core Web Vitals under **Analytics & Logs → Web Analytics → `sshourie.github.io`**.

> **Important:** Do **not** check **Dashboards → Traffic Overview** — that page only tracks Cloudflare-proxied DNS/CDN traffic and will always show `0 requests` for GitHub Pages sites. Also note that ad blockers (uBlock Origin, Brave Shields, Safari Content Blockers) can block `beacon.min.js` during self-testing; test in an Incognito window with ad-blocking off.
>
> **Note:** As long as `cloudflare_analytics_token` is empty (`""`), the site omits the analytics script completely — no broken requests or console errors.
