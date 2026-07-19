// Popup logic: list tracked sites, add new ones, reset, remove, and lock
// existing entries behind a password.

const form = document.getElementById("add-form");
const hostInput = document.getElementById("hostname");
const maxInput = document.getElementById("max-opens");
const durInput = document.getElementById("duration");
const durUnitInput = document.getElementById("duration-unit");
const formError = document.getElementById("form-error");
const listEl = document.getElementById("sites-list");
const emptyMsg = document.getElementById("empty-msg");
const lockSection = document.getElementById("lock-section");

const UNIT_TO_MS = {
  minutes: 60_000,
  hours: 3_600_000,
  days: 86_400_000,
  weeks: 604_800_000,
};

const UNIT_LABEL = {
  minutes: "min",
  hours: "hr",
  days: "day",
  weeks: "wk",
};

// In-memory flag; resets each time the popup opens.
let unlocked = false;
let authCache = null;
let lastLockKey = null;

function normalizeHost(raw) {
  let value = raw.trim().toLowerCase();
  if (!value) return "";
  // Strip scheme and path if user pasted a URL.
  try {
    if (value.includes("://")) {
      const url = new URL(value);
      value = url.hostname;
    } else {
      // Remove any leading path/query if user typed "youtube.com/watch".
      value = value.split("/")[0];
    }
  } catch {
    // fall through
  }
  if (value.startsWith("www.")) value = value.slice(4);
  return value;
}

function showError(msg) {
  formError.textContent = msg;
  formError.hidden = false;
}

function clearError() {
  formError.textContent = "";
  formError.hidden = true;
}

async function loadSites() {
  const { sites = {} } = await chrome.storage.local.get("sites");
  return sites;
}

async function saveSites(sites) {
  await chrome.storage.local.set({ sites });
}

async function loadAuth() {
  const { auth = null } = await chrome.storage.local.get("auth");
  return auth;
}

async function saveAuth(auth) {
  await chrome.storage.local.set({ auth });
}

async function clearAuth() {
  await chrome.storage.local.remove("auth");
}

function randomSalt() {
  const arr = new Uint8Array(16);
  crypto.getRandomValues(arr);
  return Array.from(arr)
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

async function hashPassword(password, salt) {
  const data = new TextEncoder().encode(`${salt}:${password}`);
  const buf = await crypto.subtle.digest("SHA-256", data);
  return Array.from(new Uint8Array(buf))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

function getDurationMs(site) {
  if (typeof site.durationMs === "number" && site.durationMs > 0) {
    return site.durationMs;
  }
  if (typeof site.durationMinutes === "number") {
    return site.durationMinutes * 60_000;
  }
  return 0;
}

function windowLabel(site) {
  const unit = site.durationUnit || "minutes";
  const value =
    typeof site.durationValue === "number"
      ? site.durationValue
      : site.durationMinutes ?? 0;
  const unitName = UNIT_LABEL[unit] || unit;
  const plural = value === 1 ? "" : "s";
  return `${value} ${unitName}${plural}`;
}

function formatTimeLeft(ms) {
  if (ms < 60_000) return "<1m left";
  const totalMins = Math.floor(ms / 60_000);
  const days = Math.floor(totalMins / (60 * 24));
  const hours = Math.floor((totalMins / 60) % 24);
  const mins = totalMins % 60;
  if (days > 0) return `${days}d ${hours}h left`;
  if (hours > 0) return `${hours}h ${mins}m left`;
  return `${mins}m left`;
}

function recentOpens(site, now) {
  const windowMs = getDurationMs(site);
  if (windowMs <= 0) return [];
  return (site.opens || []).filter((ts) => now - ts < windowMs);
}

function describeStatus(site) {
  const now = Date.now();
  const windowMs = getDurationMs(site);
  const recent = recentOpens(site, now);
  const used = recent.length;
  if (used >= site.maxOpens && windowMs > 0) {
    const oldest = Math.min(...recent);
    const unblocksIn = oldest + windowMs - now;
    return {
      label: `Blocked • ${formatTimeLeft(Math.max(0, unblocksIn))}`,
      cls: "blocked",
    };
  }
  if (used > 0) {
    return { label: `${used}/${site.maxOpens} used`, cls: "active" };
  }
  return { label: `0/${site.maxOpens} used`, cls: "" };
}

function renderSites(sites, locked) {
  listEl.innerHTML = "";
  const keys = Object.keys(sites);
  emptyMsg.hidden = keys.length > 0;

  for (const host of keys) {
    const site = sites[host];
    const status = describeStatus(site);

    const li = document.createElement("li");
    li.className = "site-item";
    li.innerHTML = `
      <div class="site-head">
        <span class="site-name"></span>
        <span class="site-status ${status.cls}"></span>
      </div>
      <div class="site-meta"></div>
      <div class="site-actions">
        <button class="secondary" data-action="reset">Reset</button>
        <button class="danger" data-action="remove">Remove</button>
      </div>
    `;
    li.querySelector(".site-name").textContent = host;
    li.querySelector(".site-status").textContent = status.label;
    const used = recentOpens(site, Date.now()).length;
    li.querySelector(".site-meta").textContent =
      `${site.maxOpens} opens within ${windowLabel(site)} \u2022 ${used} used`;

    const resetBtn = li.querySelector('[data-action="reset"]');
    const removeBtn = li.querySelector('[data-action="remove"]');
    resetBtn.disabled = locked;
    removeBtn.disabled = locked;
    if (locked) {
      resetBtn.title = "Unlock with password to modify";
      removeBtn.title = "Unlock with password to modify";
    }
    resetBtn.addEventListener("click", () => resetSite(host));
    removeBtn.addEventListener("click", () => removeSite(host));

    listEl.appendChild(li);
  }
}

function renderLockSection(auth) {
  lockSection.innerHTML = "";
  lockSection.classList.remove("locked", "unlocked");

  if (!auth) {
    // No password set: offer to create one.
    lockSection.innerHTML = `
      <div class="lock-header">
        <span>\uD83D\uDD13 No password set</span>
      </div>
      <div class="lock-body">
        <input type="password" id="new-password" placeholder="New password" />
        <input type="password" id="new-password-confirm" placeholder="Confirm password" />
        <div class="lock-actions">
          <button class="secondary" id="set-password-btn">Set password</button>
        </div>
        <p class="lock-hint">
          Setting a password locks changes and removals on existing sites. You can still add new sites without unlocking.
        </p>
        <p id="lock-error" class="error" hidden></p>
      </div>
    `;
    document
      .getElementById("set-password-btn")
      .addEventListener("click", handleSetPassword);
    return;
  }

  if (unlocked) {
    lockSection.classList.add("unlocked");
    lockSection.innerHTML = `
      <div class="lock-header">
        <span>\uD83D\uDD13 Unlocked</span>
      </div>
      <div class="lock-body">
        <div class="lock-actions">
          <button class="secondary" id="relock-btn">Lock now</button>
          <button class="danger" id="remove-password-btn">Remove password</button>
        </div>
        <p class="lock-hint">You can change or remove existing sites while unlocked. Closing this popup re-locks automatically.</p>
      </div>
    `;
    document.getElementById("relock-btn").addEventListener("click", () => {
      unlocked = false;
      refresh();
    });
    document
      .getElementById("remove-password-btn")
      .addEventListener("click", handleRemovePassword);
    return;
  }

  // Password set, currently locked.
  lockSection.classList.add("locked");
  lockSection.innerHTML = `
    <div class="lock-header">
      <span>\uD83D\uDD12 Locked</span>
    </div>
    <div class="lock-body">
      <input type="password" id="unlock-input" placeholder="Enter password to unlock" />
      <div class="lock-actions">
        <button class="secondary" id="unlock-btn">Unlock</button>
      </div>
      <p class="lock-hint">Existing sites can't be changed or removed. You can still add new sites.</p>
      <p id="lock-error" class="error" hidden></p>
    </div>
  `;
  document
    .getElementById("unlock-btn")
    .addEventListener("click", handleUnlock);
  document
    .getElementById("unlock-input")
    .addEventListener("keydown", (e) => {
      if (e.key === "Enter") handleUnlock();
    });
}

function showLockError(msg) {
  const el = document.getElementById("lock-error");
  if (!el) return;
  el.textContent = msg;
  el.hidden = false;
}

async function handleSetPassword() {
  const pw = document.getElementById("new-password").value;
  const confirm = document.getElementById("new-password-confirm").value;
  if (!pw || pw.length < 4) {
    showLockError("Password must be at least 4 characters.");
    return;
  }
  if (pw !== confirm) {
    showLockError("Passwords do not match.");
    return;
  }
  const salt = randomSalt();
  const hash = await hashPassword(pw, salt);
  await saveAuth({ salt, hash });
  unlocked = false;
  await refresh();
}

async function handleUnlock() {
  const input = document.getElementById("unlock-input");
  const pw = input.value;
  const auth = await loadAuth();
  if (!auth) return;
  const hash = await hashPassword(pw, auth.salt);
  if (hash !== auth.hash) {
    showLockError("Incorrect password.");
    input.value = "";
    return;
  }
  unlocked = true;
  await refresh();
}

async function handleRemovePassword() {
  await clearAuth();
  unlocked = false;
  await refresh();
}

function computeLockKey(auth) {
  if (!auth) return "none";
  return unlocked ? "unlocked" : "locked";
}

function renderLockIfChanged(auth) {
  const key = computeLockKey(auth);
  if (key === lastLockKey) return;
  lastLockKey = key;
  renderLockSection(auth);
}

async function refreshSites() {
  // Cheap periodic update that does NOT touch the lock section, so the
  // password input keeps focus while the user types.
  const sites = await loadSites();
  const locked = !!authCache && !unlocked;
  renderSites(sites, locked);
}

async function refresh() {
  const [sites, auth] = await Promise.all([loadSites(), loadAuth()]);
  authCache = auth;
  renderLockIfChanged(auth);
  const locked = !!auth && !unlocked;
  renderSites(sites, locked);
}

async function resetSite(host) {
  const auth = await loadAuth();
  if (auth && !unlocked) return;
  const sites = await loadSites();
  if (!sites[host]) return;
  sites[host].opens = [];
  delete sites[host].sessionEnd;
  await saveSites(sites);
  chrome.runtime.sendMessage({ type: "site-reset", host });
  refresh();
}

async function removeSite(host) {
  const auth = await loadAuth();
  if (auth && !unlocked) return;
  const sites = await loadSites();
  delete sites[host];
  await saveSites(sites);
  chrome.runtime.sendMessage({ type: "site-removed", host });
  refresh();
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  clearError();
  const host = normalizeHost(hostInput.value);
  const maxOpens = parseInt(maxInput.value, 10);
  const durationValue = parseInt(durInput.value, 10);
  const durationUnit = durUnitInput.value;

  if (!host || !host.includes(".")) {
    showError("Enter a valid hostname (e.g. youtube.com).");
    return;
  }
  if (!Number.isFinite(maxOpens) || maxOpens < 1) {
    showError("Max opens must be at least 1.");
    return;
  }
  if (!Number.isFinite(durationValue) || durationValue < 1) {
    showError("Duration must be at least 1.");
    return;
  }
  if (!UNIT_TO_MS[durationUnit]) {
    showError("Pick a valid duration unit.");
    return;
  }

  const sites = await loadSites();
  const auth = await loadAuth();
  const locked = !!auth && !unlocked;

  if (locked && sites[host]) {
    showError("This site is already tracked and is locked. Unlock to change it.");
    return;
  }

  sites[host] = {
    hostname: host,
    maxOpens,
    durationValue,
    durationUnit,
    durationMs: durationValue * UNIT_TO_MS[durationUnit],
    opens: sites[host]?.opens || [],
  };
  await saveSites(sites);
  chrome.runtime.sendMessage({ type: "site-updated", host });

  hostInput.value = "";
  maxInput.value = "3";
  durInput.value = "24";
  durUnitInput.value = "hours";
  refresh();
});

// Live-refresh status text while popup is open. Only the sites list is
// periodically re-rendered so that typing in the lock password input isn't
// interrupted by the 1s tick.
setInterval(refreshSites, 1000);
refresh();
