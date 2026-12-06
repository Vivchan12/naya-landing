# NAYA landing page

The public marketing site for NAYA, served by GitHub Pages at https://nayawellness.app.

Edit source in `src/` (`body.html`, `naya.css`, `naya.js`, `i18n_zh.py`), then run `python3 build.py`. That writes self-contained `index.html` and `naya-beta.html` (the second filename is kept so older bookmarks still reach the current page).

`/feedback/` and `/bug/` are standalone form pages. They post to the existing Google Forms endpoints.

The homepage early-bird form is built to post the same way, once a published Google Form (a "NAYA launch list" file is already in the site owner's Google Drive) has Email and Language fields, and the form's `formResponse` URL is set on `#early-bird`.
