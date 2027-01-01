"""Spočítá statistiky z veřejných i soukromých repozitářů (bez forků) přes GitHub API."""
import json, os, time, urllib.request

def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "readme-stats"}
    if os.getenv("STATS_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["STATS_TOKEN"]
    for attempt in range(10):
        req = urllib.request.Request("https://api.github.com" + path, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as r:
            if r.status == 204:      # prázdný repozitář
                return []
            if r.status != 202:
                return json.load(r)
        time.sleep(3 + 2 * attempt)  # 202: GitHub statistiku teprve počítá
    raise RuntimeError("GitHub nestihl spočítat statistiky, zkus to později")

def stats_lines():
    if not os.getenv("STATS_TOKEN"):
        if os.getenv("GITHUB_ACTIONS"):
            raise SystemExit("Chybí secret STATS_TOKEN")
        return ["Repositories: ?", "Commits: ?", "Lines of Code on GitHub: ? (?++, ?--)"]
    user = get("/user")["login"]
    repos, page = [], 1
    while batch := get(f"/user/repos?affiliation=owner&per_page=100&page={page}"):
        repos += [r for r in batch if not r["fork"]]
        page += 1
    commits = added = removed = 0
    for repo in repos:
        for c in get(f"/repos/{repo['full_name']}/stats/contributors"):
            if c["author"] and c["author"]["login"].lower() == user.lower():
                commits += c["total"]
                added += sum(w["a"] for w in c["weeks"])
                removed += sum(w["d"] for w in c["weeks"])
    return [f"Repositories: {len(repos):,}", f"Commits: {commits:,}",
            f"Lines of Code on GitHub: {added - removed:,} ({added:,}++, {removed:,}--)"]
