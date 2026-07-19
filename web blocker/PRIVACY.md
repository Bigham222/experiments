# Privacy Policy for Site Limiter

_Last updated: 2026-04-23_

Site Limiter ("the extension") is designed to help you moderate your own
browsing. This policy explains what data it handles.

## Data we collect

**None.** Site Limiter does not collect, transmit, sell, or share any
personal data. No analytics, no telemetry, no remote servers.

## Data that stays on your device

The extension stores the following information locally in
`chrome.storage.local`, which is sandboxed per-extension and per-user on
your machine:

- The list of websites you have chosen to limit.
- The configuration for each website (max opens, time window).
- Timestamps of your most recent opens for each limited site, used to
  enforce the rolling window. Old timestamps are discarded automatically.
- A salted SHA-256 hash of the optional lock password. The password itself
  is **never** stored; only the hash.

This data never leaves your device.

## Permissions and how they are used

- `storage` — saves your settings and counters locally.
- `tabs` — reads the URL of the current tab to distinguish "new entry to a
  site" from "reload / internal link".
- `webNavigation` — notifies the extension when you start navigating to a
  new URL so it can enforce the limits.
- `<all_urls>` host permission — allows the extension to match navigations
  against any site you add to your own block list.

## Third parties

There are no third-party services, SDKs, trackers, or advertising networks
embedded in this extension.

## Children

The extension does not knowingly collect data from anyone, including
children under 13.

## Changes to this policy

Any material changes will be reflected by updating the "Last updated" date
above and, where appropriate, within the extension's store listing notes.

## Contact

For questions about this policy, open an issue on the project's GitHub
repository or contact the developer at the email address listed on the
Chrome Web Store item page.
