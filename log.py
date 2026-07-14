"""Run logging for the Bangla News Aggregator.

Log format (pipe-delimited, one entry per line):
    timestamp|success|source|fetched|inserted|error

Success is "1" (ok) or "0" (failed).
"""

from datetime import datetime
from config import LOG_FILE


def log_entry(success, source, fetched=0, inserted=0, error=""):
    """Append one log line. Creates the file if it doesn't exist."""
    ts = datetime.now().isoformat()
    ok = "1" if success else "0"
    # Replace any pipes or newlines in the error message to keep the format clean
    error_clean = str(error).replace("|", "/").replace("\n", " ")[:500]
    line = f"{ts}|{ok}|{source}|{fetched}|{inserted}|{error_clean}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line)


def get_recent_runs(n=50):
    """Return last N log entries as list of dicts, most recent first."""
    entries = _read_all()
    return entries[-n:][::-1]


def get_last_run_per_source():
    """
    Scan log in reverse and return the most recent entry for each source.
    Returns dict: {source_name: {entry_dict}}
    """
    entries = _read_all()
    result = {}
    for entry in reversed(entries):
        src = entry["source"]
        if src == "SUMMARY":
            continue
        if src not in result:
            result[src] = entry
    return result


def get_summary_stats():
    """
    Return aggregate stats from SUMMARY entries.
    Returns dict with: total_runs, successful_runs, failed_runs, last_run_time
    """
    entries = _read_all()
    summaries = [e for e in entries if e["source"] == "SUMMARY"]
    if not summaries:
        return {
            "total_runs": 0,
            "successful_runs": 0,
            "failed_runs": 0,
            "last_run_time": None,
        }
    return {
        "total_runs": len(summaries),
        "successful_runs": sum(1 for s in summaries if s["success"]),
        "failed_runs": sum(1 for s in summaries if not s["success"]),
        "last_run_time": summaries[-1]["timestamp"],
    }


def _read_all():
    """Read and parse all log entries. Returns list of dicts, oldest first."""
    entries = []
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split("|")
                if len(parts) < 6:
                    continue
                entries.append({
                    "timestamp": parts[0],
                    "success": parts[1] == "1",
                    "source": parts[2],
                    "fetched": int(parts[3]) if parts[3].isdigit() else 0,
                    "inserted": int(parts[4]) if parts[4].isdigit() else 0,
                    "error": parts[5],
                })
    except FileNotFoundError:
        return []
    return entries
