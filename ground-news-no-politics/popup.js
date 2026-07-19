"use strict";

const enabledEl = document.getElementById("enabled");
const keywordsEl = document.getElementById("keywords");
const countEl = document.getElementById("count");
const saveBtn = document.getElementById("save");
const resetBtn = document.getElementById("reset");

// Load current settings into the UI.
chrome.storage.sync.get({ gnnpEnabled: true, gnnpKeywords: null }, (cfg) => {
  enabledEl.checked = cfg.gnnpEnabled !== false;
  if (Array.isArray(cfg.gnnpKeywords) && cfg.gnnpKeywords.length) {
    keywordsEl.value = cfg.gnnpKeywords.join("\n");
  }
});

// Ask the active Ground News tab how many cards it has hidden.
function refreshCount() {
  chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    const tab = tabs && tabs[0];
    if (!tab || !tab.id || !/^https:\/\/ground\.news\//.test(tab.url || "")) {
      countEl.textContent = "Open ground.news to see hidden count.";
      return;
    }
    chrome.tabs.sendMessage(tab.id, { type: "gnnp:getCount" }, (resp) => {
      if (chrome.runtime.lastError || !resp) {
        countEl.textContent = "Hidden on this page: 0";
        return;
      }
      countEl.textContent = "Hidden on this page: " + resp.count;
    });
  });
}
refreshCount();

// Toggle on/off immediately.
enabledEl.addEventListener("change", () => {
  chrome.storage.sync.set({ gnnpEnabled: enabledEl.checked }, () => {
    setTimeout(refreshCount, 400);
  });
});

function parseKeywords() {
  return keywordsEl.value
    .split(/\r?\n/)
    .map((s) => s.trim().toLowerCase())
    .filter(Boolean);
}

saveBtn.addEventListener("click", () => {
  const kw = parseKeywords();
  chrome.storage.sync.set({ gnnpKeywords: kw.length ? kw : null }, () => {
    setTimeout(refreshCount, 400);
  });
});

resetBtn.addEventListener("click", () => {
  keywordsEl.value = "";
  chrome.storage.sync.set({ gnnpKeywords: null }, () => {
    setTimeout(refreshCount, 400);
  });
});
