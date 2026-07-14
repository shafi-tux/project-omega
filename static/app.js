/**
 * Bangla News Aggregator — client-side enhancements.
 * Vanilla JS. No framework. No build step.
 */

/* ── Relative timestamps (English) ─────────── */

function relativeTime(isoString) {
    var then = new Date(isoString);
    var now  = new Date();
    var diffMs  = now - then;
    var diffSec = Math.floor(diffMs / 1000);
    var diffMin = Math.floor(diffSec / 60);
    var diffHr  = Math.floor(diffMin / 60);
    var diffDay = Math.floor(diffHr / 24);

    if (diffSec < 10)  return "just now";
    if (diffSec < 60)  return diffSec + " sec ago";
    if (diffMin === 1) return "1 min ago";
    if (diffMin < 60)  return diffMin + " min ago";
    if (diffHr === 1)  return "1 hour ago";
    if (diffHr < 24)   return diffHr + " hours ago";
    if (diffDay === 1) return "yesterday";
    if (diffDay < 30)  return diffDay + " days ago";

    // Fallback: readable date in English
    return then.toLocaleDateString("en-US", {
        year: "numeric", month: "short", day: "numeric"
    });
}

function updateTimestamps() {
    var times = document.querySelectorAll("time[datetime]");
    for (var i = 0; i < times.length; i++) {
        var el  = times[i];
        var iso = el.getAttribute("datetime");
        if (!iso) continue;
        var text = el.textContent.trim();
        // Only replace if unchanged (server-rendered ISO)
        if (text === iso || text === iso.slice(0, 16) || text === iso.slice(0, 19)) {
            el.textContent = relativeTime(iso);
        }
    }
}

/* ── Category filter toggle ────────────────── */

function toggleCategories() {
    var extra = document.getElementById("filterExtra");
    var btn   = document.getElementById("catToggle");
    if (!extra || !btn) return;
    var isOpen = extra.style.display !== "none";
    if (isOpen) {
        extra.style.display = "none";
        var count = extra.querySelectorAll(".filter-pill").length;
        btn.textContent = "+" + count + " more";
    } else {
        extra.style.display = "flex";
        btn.textContent = "Show less";
    }
}

/* ── Log table toggle ──────────────────────── */

function toggleLog() {
    var table = document.getElementById("logTable");
    var btn   = document.getElementById("logToggle");
    if (!table || !btn) return;
    var isOpen = table.classList.toggle("open");
    btn.textContent = isOpen ? "Recent Log" : "Recent Log";
    // Add a subtle arrow indicator via CSS class on the button
    btn.classList.toggle("open", isOpen);
}

/* ── Init ──────────────────────────────────── */

document.addEventListener("DOMContentLoaded", function () {
    updateTimestamps();
});
