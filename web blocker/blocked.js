const params = new URLSearchParams(location.search);
const host = params.get("host") || "this site";
const reason = params.get("reason") || "";

document.getElementById("host-line").textContent =
  `You've reached your limit for ${host}.`;

const reasonEl = document.getElementById("reason-line");
if (reason === "opens-exhausted") {
  reasonEl.textContent =
    "You've used all of your allowed opens within the configured window.";
} else if (reason === "time-up") {
  // legacy reason from previous versions
  reasonEl.textContent = "Your session time ran out.";
} else {
  reasonEl.textContent = "";
}
