# NAYA landing page

The public marketing site for NAYA, served by GitHub Pages at https://nayawellness.app.

Edit source in `src/` (`body.html`, `naya.css`, `naya.js`, `i18n_zh.py`), then run `python3 build.py`. That writes self-contained `index.html` and `naya-beta.html` (kept in sync so older bookmarks still reach the current page). Chinese strings still waiting for a translation are marked `[placeholder]` in `src/i18n_zh.py`.

`/feedback/` and `/bug/` are standalone form pages. They post to the existing Google Forms endpoints.
