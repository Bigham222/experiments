// Service worker: intercepts navigations to tracked sites and enforces a
// rolling-window limit (max N opens within a time window per site).

const BLOCKED_PAGE = chrome.runtime.getURL("blocked.html");

function getWindowMs(site) {
  // Primary field name is durationMs; kept as-is for storage compatibility.
  if (typeof site.durationMs === "number" && site.durationMs > 0) {
    return site.durationMs;
  }
  if (typeof site.durationMinutes === "number") {
    return site.durationMinutes * 60_000;
  }
  return 0;
}

function matchesHost(host, targetHost) {
  // Match exact host or any subdomain (e.g. m.youtube.com matches youtube.com).
  if (!host || !targetHost) return false;
  host = host.toLowerCase();
  if (host.startsWith("www.")) host = host.slice(4);
  return host === targetHost || host.endsWith("." + targetHost);
}

async function getSites() {
  const { sites = {} } = await chrome.storage.local.get("sites");
  return sites;
}

async function setSites(sites) {
  await chrome.storage.local.set({ sites });
}

function findMatchingSite(sites, urlString) {
  let url;
  try {
    url = new URL(urlString);
  } catch {
    return null;
  }
  const host = url.hostname;
  for (const key of Object.keys(sites)) {
    if (matchesHost(host, key)) return key;
  }
  return null;
}

function isInternal(urlString) {
  if (!urlString) return true;
  return (
    urlString.startsWith("chrome://") ||
    urlString.startsWith("chrome-extension://") ||
    urlString.startsWith("edge://") ||
    urlString.startsWith("about:") ||
    urlString.startsWith("moz-extension://")
  );
}

async function redirectTabToBlocked(tabId, host, reason) {
  const target = `${BLOCKED_PAGE}?host=${encodeURIComponent(host)}&reason=${encodeURIComponent(reason)}`;
  try {
    await chrome.tabs.update(tabId, { url: target });
  } catch (e) {
    // Tab may have been closed; ignore.
  }
}

// Returns the current URL of the tab BEFORE the navigation commits, so we
// can tell whether this navigation is a continuation within the same host.
async function getCurrentTabUrl(tabId) {
  try {
    const tab = await chrome.tabs.get(tabId);
    return tab?.url || null;
  } catch {
    return null;
  }
}

async function handleNavigation(tabId, urlString) {
  if (isInternal(urlString)) return;

  const sites = await getSites();
  const host = findMatchingSite(sites, urlString);
  if (!host) return;

  const site = sites[host];
  const now = Date.now();
  const windowMs = getWindowMs(site);
  if (windowMs <= 0) return; // misconfigured; don't block

  // Purge opens older than the window so we always work with the current
  // rolling count.
  site.opens = (site.opens || []).filter((ts) => now - ts < windowMs);

  // If the tab was already on this host, treat this navigation as a
  // continuation (reload, internal link) and don't count a new open.
  const prevUrl = await getCurrentTabUrl(tabId);
  let continuation = false;
  if (prevUrl) {
    try {
      const prev = new URL(prevUrl);
      continuation = matchesHost(prev.hostname, host);
    } catch {
      continuation = false;
    }
  }

  if (continuation) {
    await setSites(sites);
    return;
  }

  // New entry. If already at the cap, block.
  if (site.opens.length >= site.maxOpens) {
    await setSites(sites);
    await redirectTabToBlocked(tabId, host, "opens-exhausted");
    return;
  }

  // Otherwise record this open and allow it through.
  site.opens.push(now);
  await setSites(sites);
}

chrome.webNavigation.onBeforeNavigate.addListener((details) => {
  if (details.frameId !== 0) return;
  handleNavigation(details.tabId, details.url);
});

// Fallback for SPA-style URL changes and restored tabs.
chrome.tabs.onUpdated.addListener((tabId, changeInfo) => {
  if (!changeInfo.url) return;
  handleNavigation(tabId, changeInfo.url);
});

// Clean up any leftover session-end alarms from previous versions and
// strip stale `sessionEnd` fields from stored sites.
async function cleanupLegacy() {
  try {
    const alarms = await chrome.alarms.getAll();
    for (const a of alarms) {
      if (a.name.startsWith("session-end:")) {
        await chrome.alarms.clear(a.name);
      }
    }
  } catch {
    // alarms permission might be missing; ignore.
  }
  const sites = await getSites();
  let changed = false;
  for (const host of Object.keys(sites)) {
    if ("sessionEnd" in sites[host]) {
      delete sites[host].sessionEnd;
      changed = true;
    }
  }
  if (changed) await setSites(sites);
}

chrome.runtime.onInstalled.addListener(cleanupLegacy);
chrome.runtime.onStartup.addListener(cleanupLegacy);
