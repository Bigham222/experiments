/*
 * Ground News - No Politics
 * Scans the page for headlines/story cards and hides any that look political,
 * based on a keyword list. Works with the SPA / infinite-scroll layout via a
 * MutationObserver.
 */
(() => {
  "use strict";

  // Default political keywords (case-insensitive, matched as whole words where
  // sensible). Users can add their own via the popup.
  const DEFAULT_KEYWORDS = [
    "politic", "election", "ballot", "vote", "voter", "voting",
    "congress", "senate", "senator", "house of representatives",
    "white house", "president", "presidential", "vice president",
    "republican", "democrat", "democratic party", "gop", "libertarian",
    "conservative", "liberal", "left-wing", "right-wing", "far-right", "far-left",
    "trump", "biden", "harris", "obama", "desantis", "newsom", "pelosi",
    "mcconnell", "schumer", "vance", "walz",
    "campaign", "caucus", "midterm", "filibuster", "impeach",
    "supreme court", "scotus", "legislation", "lawmaker",
    "governor", "parliament", "prime minister",
    "partisan", "bipartisan",
    "immigration", "tariff", "abortion", "gun control",
    "capitol", "filibuster", "pentagon", "diplomat", "sanction",
    "putin", "zelensky", "netanyahu", "xi jinping", "kremlin",
    "left wing", "right wing", "maga", "deep state"
  ];

  const STATE = {
    enabled: true,
    keywords: DEFAULT_KEYWORDS.slice(),
    hiddenCount: 0
  };

  const HIDDEN_ATTR = "data-gnnp-hidden";
  const CHECKED_ATTR = "data-gnnp-checked";

  let keywordRegex = buildRegex(STATE.keywords);

  function buildRegex(keywords) {
    if (!keywords || keywords.length === 0) return null;
    const escaped = keywords
      .map((k) => String(k).trim().toLowerCase())
      .filter(Boolean)
      .map((k) => k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
    if (escaped.length === 0) return null;
    // Word-ish boundaries: avoid matching inside larger words for short tokens.
    return new RegExp("(?:^|[^a-z])(" + escaped.join("|") + ")(?:[^a-z]|$)", "i");
  }

  function isPolitical(text) {
    if (!keywordRegex || !text) return false;
    return keywordRegex.test(text.toLowerCase());
  }

  // How many distinct story headlines live inside a node. Used to make sure we
  // only ever hide a single-story card, never a container that wraps the feed.
  function headlineCount(node) {
    if (!node || !node.querySelectorAll) return 0;
    return node.querySelectorAll("h1, h2, h3, h4").length;
  }

  // Find the smallest-but-complete "card" container to hide for a headline.
  // We climb upward only while the parent still contains a single story, so a
  // single match can never take down a grouping/feed wrapper.
  function findCard(el) {
    let best = el;
    let node = el;
    for (let i = 0; i < 8 && node.parentElement; i++) {
      const parent = node.parentElement;
      if (parent === document.body || parent.tagName === "MAIN") break;
      // Stop before absorbing a container that holds more than one headline.
      if (headlineCount(parent) > 1) break;
      node = parent;
      best = parent;
      const tag = parent.tagName ? parent.tagName.toLowerCase() : "";
      const testid = parent.dataset && parent.dataset.testid;
      if (tag === "article" || tag === "li") break;
      if (parent.getAttribute && parent.getAttribute("role") === "article") break;
      if (testid && /story|card/i.test(testid)) break;
    }
    return best;
  }

  // Candidate headline selectors on ground.news.
  const HEADLINE_SELECTORS = [
    "h1", "h2", "h3", "h4",
    "[class*='headline']",
    "[class*='Headline']"
  ].join(",");

  // Headlines longer than this are almost certainly a concatenated text blob
  // (e.g. an anchor wrapping a whole card), not a real headline.
  const MAX_HEADLINE_LEN = 200;

  function scan(root) {
    if (!STATE.enabled) return;
    const scope = root && root.querySelectorAll ? root : document;
    const nodes = scope.querySelectorAll(HEADLINE_SELECTORS);
    nodes.forEach((node) => {
      if (node.hasAttribute(CHECKED_ATTR)) return;
      node.setAttribute(CHECKED_ATTR, "1");
      const text = (node.textContent || "").trim();
      if (text.length < 4 || text.length > MAX_HEADLINE_LEN) return;
      if (isPolitical(text)) {
        const card = findCard(node);
        // Final safety net: never hide something that still wraps multiple
        // stories (prevents nuking the whole feed from one match).
        if (card && !card.hasAttribute(HIDDEN_ATTR) && headlineCount(card) <= 1) {
          card.setAttribute(HIDDEN_ATTR, "1");
          STATE.hiddenCount += 1;
        }
      }
    });
  }

  function unhideAll() {
    document.querySelectorAll("[" + HIDDEN_ATTR + "]").forEach((el) => {
      el.removeAttribute(HIDDEN_ATTR);
    });
    document.querySelectorAll("[" + CHECKED_ATTR + "]").forEach((el) => {
      el.removeAttribute(CHECKED_ATTR);
    });
    STATE.hiddenCount = 0;
  }

  function rescanFromScratch() {
    document.querySelectorAll("[" + CHECKED_ATTR + "]").forEach((el) => {
      el.removeAttribute(CHECKED_ATTR);
    });
    document.querySelectorAll("[" + HIDDEN_ATTR + "]").forEach((el) => {
      el.removeAttribute(HIDDEN_ATTR);
    });
    STATE.hiddenCount = 0;
    scan(document);
  }

  // Debounced observer to handle infinite scroll / client-side navigation.
  let pending = null;
  const observer = new MutationObserver(() => {
    if (pending) return;
    pending = setTimeout(() => {
      pending = null;
      scan(document);
    }, 250);
  });

  function start() {
    observer.observe(document.body, { childList: true, subtree: true });
    scan(document);
  }

  // Load settings, then start.
  function init() {
    try {
      chrome.storage.sync.get(
        { gnnpEnabled: true, gnnpKeywords: null },
        (cfg) => {
          STATE.enabled = cfg.gnnpEnabled !== false;
          if (Array.isArray(cfg.gnnpKeywords) && cfg.gnnpKeywords.length) {
            STATE.keywords = cfg.gnnpKeywords;
            keywordRegex = buildRegex(STATE.keywords);
          }
          start();
        }
      );
    } catch (e) {
      // storage unavailable; run with defaults.
      start();
    }
  }

  // React to popup changes live.
  try {
    chrome.storage.onChanged.addListener((changes, area) => {
      if (area !== "sync") return;
      if (changes.gnnpEnabled) {
        STATE.enabled = changes.gnnpEnabled.newValue !== false;
        if (!STATE.enabled) {
          unhideAll();
        } else {
          rescanFromScratch();
        }
      }
      if (changes.gnnpKeywords) {
        const kw = changes.gnnpKeywords.newValue;
        STATE.keywords = Array.isArray(kw) && kw.length ? kw : DEFAULT_KEYWORDS.slice();
        keywordRegex = buildRegex(STATE.keywords);
        if (STATE.enabled) rescanFromScratch();
      }
    });
  } catch (e) {
    /* no-op */
  }

  // Respond to popup requests for the current hidden count.
  try {
    chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
      if (msg && msg.type === "gnnp:getCount") {
        sendResponse({ count: STATE.hiddenCount, enabled: STATE.enabled });
      }
      return true;
    });
  } catch (e) {
    /* no-op */
  }

  if (document.body) {
    init();
  } else {
    window.addEventListener("DOMContentLoaded", init, { once: true });
  }
})();
