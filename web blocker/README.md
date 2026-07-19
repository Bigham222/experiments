# Site Limiter

A Chrome / Edge extension (Manifest V3) that lets you cap how many times you
can open specific websites and how long each visit lasts. Once you've used up
your opens, the site is blocked until you reset it.

## Features

- Track multiple websites, each with its own limits.
- Configure **max opens** and a rolling **window** (minutes / hours / days /
  weeks) — e.g. "3 opens within 24 hours".
- After the allowed opens are used within the window, the site is blocked
  until one of those opens rolls out of the window (or you reset).
- Optional **password lock**: once a password is set, existing sites can't be
  reset or removed and their settings can't be overwritten. You can still add
  new sites without unlocking.
- Matches subdomains (e.g. `m.youtube.com` and `www.youtube.com` both count
  toward a `youtube.com` entry).

## Install (load unpacked)

1. Open `chrome://extensions` (or `edge://extensions`).
2. Enable **Developer mode** (top-right).
3. Click **Load unpacked** and select this folder.
4. Click the extension icon to open the popup.

## Usage

1. Enter a website (e.g. `youtube.com`).
2. Choose **Max opens** — how many times you can open the site.
3. Choose **Within** — a number plus a unit (minutes / hours / days / weeks)
   that defines the rolling window those opens count against.
4. Click **Add site**. Repeat for as many sites as you want.

Example: Max opens = `3`, Within = `24 hours` → you can open the site 3 times
in any 24-hour period. After the 3rd open, the site is blocked until the
oldest open is more than 24 hours ago.

Each card in the list shows:
- Configuration (e.g. `3 opens within 24 hours`) and how many are used right
  now.
- Status (`X/Y used` or `Blocked • unblocks in Zm`).
- **Reset** button — clears the open history for that site.
- **Remove** button — deletes the entry entirely.

### Password lock

At the top of the popup there's a lock panel:
- **No password set**: type + confirm a password and click **Set password**.
- **Locked**: type the password and click **Unlock** to temporarily enable
  Reset / Remove / overwrite. The popup re-locks automatically when closed.
- **Unlocked**: **Lock now** re-locks immediately; **Remove password** clears
  the password entirely.

While locked:
- Reset and Remove buttons on existing sites are disabled.
- Trying to re-add an already-tracked hostname is blocked (so settings can't
  be overwritten).
- Adding brand-new hostnames still works.

The password is stored as a salted SHA-256 hash in
`chrome.storage.local`; it's not a high-security secret but it keeps you from
casually undoing your own rules.

## How the limits work

- Each time you navigate to a tracked host from somewhere else, the extension
  records a timestamp ("open").
- Reloads and internal navigation within the same host do **not** count as a
  new open.
- Opens older than the configured window are ignored (rolling window).
- If the number of opens inside the window reaches `maxOpens`, the next
  attempt to navigate to that host is redirected to the block page.
- The site unblocks automatically once enough opens fall out of the window
  (or when you hit **Reset**).

## Files

- `manifest.json` — extension manifest (MV3).
- `background.js` — service worker: tracks navigations, starts sessions,
  schedules timeouts, redirects blocked tabs.
- `popup.html` / `popup.css` / `popup.js` — configuration UI.
- `blocked.html` / `blocked.css` / `blocked.js` — block page shown when a
  limit is reached.
