#!/usr/bin/env python3
"""prayer_times.py [today | tomorrow | YYYY-MM-DD] [--city "Cairo, Egypt"]

Fetches Muslim prayer times via the local SearXNG MCP server (http://127.0.0.1:8000/mcp),
saves them to Meta/scratch/prayers.md, and prints them cleanly for /muslim.

Calling the MCP server from Python avoids sending MCP/tool_reference content blocks
through llama-server's Jinja template (which can raise "Unexpected item type in content.").
"""
import argparse, datetime as dt, json, os, re, sys, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import new_note as nn

MCP_URL = os.environ.get("SEARXNG_MCP_URL", "http://127.0.0.1:8000/mcp")
OUT = nn.VAULT / "Meta" / "scratch" / "prayers.md"
PRAYERS = ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"]
REQUIRED = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]
PREFERRED = ("timesprayer.com", "islamicfinder.org", "aladhan.com", "muslimpro.com", "timeanddate.com", "salahtimes.com")
TIME_RE = re.compile(r"\b(\d{1,2}):(\d{2})(?:\s*(AM|PM))?\b", re.I)


def to_24h(h, m, ampm=None, prayer=None):
    h, m = int(h), int(m)
    if ampm:
        ap = ampm.upper()
        if ap == "PM" and h != 12:
            h += 12
        elif ap == "AM" and h == 12:
            h = 0
    elif prayer in ("Asr", "Maghrib", "Isha") and 1 <= h <= 11:
        h += 12
    if not (0 <= h <= 23 and 0 <= m <= 59):
        return None
    return f"{h:02d}:{m:02d}"


def parse_date_arg(s):
    s = (s or "").strip().lower()
    today = dt.date.today()
    if s in ("", "today"):
        return today
    if s == "tomorrow":
        return today + dt.timedelta(days=1)
    try:
        return dt.date.fromisoformat(s)
    except ValueError:
        sys.exit("Use a date like 2026-12-18, or 'today' / 'tomorrow'.")


def mcp_call(tool, arguments):
    def post(body, sid=None):
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if sid:
            headers["mcp-session-id"] = sid
        req = urllib.request.Request(MCP_URL, data=json.dumps(body).encode(), headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.headers.get("mcp-session-id"), resp.read().decode("utf-8", errors="replace")

    sid, _ = post({
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "qnotes-prayer", "version": "1.0"}},
    })
    post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    _, raw = post({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": tool, "arguments": arguments},
    }, sid)
    for line in raw.splitlines():
        if line.startswith("data: "):
            payload = json.loads(line[6:])
            res = payload.get("result", {})
            if res.get("isError"):
                raise RuntimeError(str(res))
            sc = res.get("structuredContent")
            if isinstance(sc, dict) and "result" in sc:
                return str(sc["result"])
            parts = [c.get("text", "") for c in res.get("content", []) if c.get("type") == "text"]
            return "\n".join(parts)
    raise RuntimeError(f"Unexpected MCP response from {MCP_URL}")


def parse_results(text):
    items = []
    blocks = re.split(r"\n(?=\d+\.\s+)", text.strip())
    for b in blocks:
        lines = [ln.strip() for ln in b.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        title = re.sub(r"^\d+\.\s+", "", lines[0])
        url = lines[1] if lines[1].startswith("http") else ""
        snippet = " ".join(lines[2:]) if url else " ".join(lines[1:])
        items.append({"title": title, "url": url, "snippet": snippet})
    return items


def date_variants(d):
    return [
        d.isoformat(),
        f"{d:%B} {d.day}, {d.year}",
        f"{d.day} {d:%B} {d.year}",
        f"{d:%b} {d.day}, {d.year}",
        f"{d.day} {d:%b} {d.year}",
        f"{d.day:02d} {d:%b}",
        f"{d:%B} {d.day}",
    ]


def has_date(text, d):
    low = text.lower()
    return any(v.lower() in low for v in date_variants(d))


def extract_named(text):
    found = {}
    aliases = {"Fajr": r"faj[e]?r", "Sunrise": r"sunrise|shurooq|shuruq", "Dhuhr": r"dhuhr|duhr|duhar|zuhr",
               "Asr": r"asr", "Maghrib": r"magh?rib", "Isha": r"ishaa?"}
    for name, pat in aliases.items():
        m = re.search(rf"\b(?:{pat})\b[^0-9]{{0,12}}(\d{{1,2}}):(\d{{2}})(?:\s*(AM|PM))?", text, re.I)
        if m:
            t = to_24h(m.group(1), m.group(2), m.group(3), prayer=name)
            if t:
                found[name] = t
    return found


def extract_row_for_date(text, d):
    """Find a monthly table row for date d containing 5 or 6 times (Fajr, [Sunrise,] Dhuhr, Asr, Maghrib, Isha)."""
    iso = d.isoformat()
    pats = [re.escape(iso), rf"\b{d:%b}\w*\s+0?{d.day}\b", rf"\b0?{d.day}\s+{d:%b}\w*\b"]
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        if any(re.search(p, ln, re.I) for p in pats):
            window = " ".join(lines[i:i + 8])
            times = TIME_RE.findall(window)
            if len(times) >= 6:
                names = PRAYERS
                raw = times[:6]
            elif len(times) == 5:
                names = REQUIRED
                raw = times[:5]
            else:
                continue
            out = {}
            for name, (h, m, ap) in zip(names, raw):
                t = to_24h(h, m, ap, prayer=name)
                if t:
                    out[name] = t
            if all(k in out for k in REQUIRED) and out["Fajr"] < out["Dhuhr"] < out["Asr"] < out["Maghrib"] < out["Isha"]:
                return out
    return {}


def clean_url(url):
    return url if url.startswith(("https://", "http://")) and not url.startswith("http:///") else ""


def find_prayers(d, city):
    short_city = city.split(",")[0].strip()
    queries = [
        f"{short_city} prayer times {d:%B} {d.day} {d.year} Fajr Dhuhr Asr Maghrib Isha",
        f"{short_city} prayer times list {d:%Y-%m}",
    ]
    seen_urls = []
    snippet_fallback = None
    for q in queries:
        try:
            raw = mcp_call("web_search", {"query": q, "max_results": 8})
        except Exception as e:
            return {}, "", f"SearXNG MCP call failed at {MCP_URL}: {e}"
        items = parse_results(raw)
        for it in items:
            u = clean_url(it["url"])
            joined = f"{it['title']} {it['snippet']}"
            if has_date(joined, d):
                found = extract_named(joined)
                if all(k in found for k in REQUIRED) and "Sunrise" in found and u:
                    return found, u, ""
                if all(k in found for k in REQUIRED) and snippet_fallback is None:
                    snippet_fallback = (found, u or it["title"])
            if u and u not in seen_urls:
                seen_urls.append(u)

    # Pass 2: fetch preferred pages (gives consistent Sunrise + all 5 prayers + real URL).
    seen_urls.sort(key=lambda u: (0 if f"{d:%Y-%m}" in u else 1,
                                  0 if any(dom in u.lower() for dom in PREFERRED) else 1))
    for u in seen_urls[:4]:
        try:
            page = mcp_call("fetch_url", {"url": u, "max_chars": 25000})
        except Exception:
            continue
        found = extract_row_for_date(page, d)
        if all(k in found for k in REQUIRED):
            return found, u, ""
        if has_date(page, d):
            found = extract_named(page)
            if all(k in found for k in REQUIRED):
                return found, u, ""

    if snippet_fallback:
        return snippet_fallback[0], snippet_fallback[1], ""
    return {}, "", f"Could not verify exact {short_city} prayer times for {d.isoformat()} from SearXNG results."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("date", nargs="?", default="today")
    ap.add_argument("--city", default="Cairo, Egypt")
    args = ap.parse_args()
    d = parse_date_arg(args.date)

    found, source, err = find_prayers(d, args.city)
    if err:
        sys.exit(f"ERROR: {err}")

    lines = [
        f"Date: {d.isoformat()} ({d:%A})",
        f"City: {args.city}",
        f"Source: {source}",
    ]
    for name in PRAYERS:
        if name in found:
            lines.append(f"- {name}: {found[name]}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    note_path, _ = nn.ensure("day", d)
    print(f"SAVED: {OUT.relative_to(nn.VAULT).as_posix()}")
    print(f"TARGET DATE: {d.isoformat()} ({d:%A})")
    print(f"Daily note: {note_path.relative_to(nn.VAULT).as_posix()}")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
