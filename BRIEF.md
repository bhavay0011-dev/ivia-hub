# IVIA Solutions (group hub) — brief

- **Site:** https://www.iviasolutions.in (GitHub Pages, CNAME in repo). Replaces the old Solutions site at this domain.
- **What:** main site for the three IVIA brands: IVIA Marketing (marketing.iviasolutions.in), IVIA Studio (studio.iviasolutions.in), IVIA Technologies (tech.iviasolutions.in).
- **Pages:** home, /about, /connect (contact), /terms, /refund-policy, /privacy-notice, 404. Plus a redirect stub for every page of the old Solutions site (e.g. /meta-ads, /blog, /contact, /privacy) to the same path on marketing.iviasolutions.in, keeping query strings (UTMs) and hashes. Unknown paths also go to marketing via 404.html.
- **Legal entity:** IVIA Marketing Solutions LLP (`LEGAL` and `ADDRESS` in build.py). All IVIA names are brands of it, so never call them separate companies.
- **Contacts:** connect@iviasolutions.in, support@iviasolutions.in, WhatsApp/phone +91 86 07 07 05 05.
- **Rules:** no invented clients, numbers or legal details. SEO and GEO on every page. Chat assistant persona `group` through the shared Worker.
- **Tracking:** same tracking.js as Studio/Tech (GA4 G-GDV2GVXPKS, Meta Pixel 1090310874025270, Clarity vr3gfchndq).

## Build
`python3 build/build.py` regenerates pages, stubs (from `git ls-files` of ~/Downloads/iviasolutions-site), sitemap.xml, robots.txt, llms.txt and assets/chat-kb.js. Bump `V` on CSS/JS changes.

## Before go-live
The Marketing repo must switch its CNAME to marketing.iviasolutions.in before this repo claims www.iviasolutions.in (GitHub allows one repo per custom domain).
