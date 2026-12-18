# NAYA landing page

The public landing page for NAYA, served by GitHub Pages at https://nayawellness.app.

- `index.html` is the page. It is hand-written and self-contained (CSS, JS and the zh-Hant-HK / zh-Hans text are inline; English is in the markup). Edit it directly.
- `naya-beta.html` is an identical copy, so the old beta URL shows the same page. After editing, run `cp index.html naya-beta.html`.
- `assets/screens/` holds the app screenshots (iOS Simulator, 18 Dec 2026, resized to 540 px WebP).
- Fonts, logo and Yutu come from `assets/forms/`, shared with the `feedback/` and `bug/` form pages.

`src/`, `build.py` and the other scripts built the earlier beta-tester manual page. They are kept for reference only. Do not run `build.py` to make this page.
