# Ground News - No Politics

A Chrome/Edge (Manifest V3) extension that hides political headlines and story
cards on [ground.news](https://ground.news).

## How it works

A content script scans the page for headlines and story cards and hides any
whose text matches a list of political keywords. It uses a `MutationObserver`
so it keeps working through infinite scroll and client-side navigation.

You can toggle the filter on/off and customize the keyword list from the
extension popup. Settings sync via `chrome.storage.sync`.

## Install (load unpacked)

1. Open `chrome://extensions` (or `edge://extensions`).
2. Enable **Developer mode** (top-right toggle).
3. Click **Load unpacked**.
4. Select this folder: `ground-news-no-politics`.
5. Open https://ground.news — political stories will be hidden.

Click the extension icon to open the popup, where you can:
- Turn filtering on/off (applies live).
- Replace the keyword list (one keyword per line). Leave empty to use defaults.
- See how many cards were hidden on the current page.

## Customizing keywords

The default keyword list lives in `content.js` (`DEFAULT_KEYWORDS`). The popup
lets you override it without editing code. Matching is case-insensitive and
uses loose word boundaries so short tokens (e.g. `vote`) don't match inside
unrelated words.

## Notes / limitations

- Detection is keyword-based, so it can miss some political stories or
  occasionally hide a borderline one. Tune the keyword list to taste.
- Ground News markup may change over time; if cards stop being hidden, the
  selectors in `content.js` (`HEADLINE_SELECTORS` / `findCard`) may need
  updating.
- No icons are bundled; Chrome shows a default placeholder icon. Add an
  `icons` block to `manifest.json` if you want custom ones.
