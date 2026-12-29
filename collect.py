#!/usr/bin/env python3
"""Collect usage statistics for all public rbalage GitHub repositories.

Data sources (GitHub REST API via the `gh` CLI):
  - /users/rbalage/repos           public repo metadata (stars, forks, ...)
  - /repos/.../releases            release assets + download_count
  - /repos/.../traffic/*           views, clones, referrers, paths (14 days)

Traffic endpoints need push access (a PAT with Administration: read), so the
script keeps working with the default GitHub Actions token: public data is
refreshed and the last known traffic snapshot is carried forward.

Outputs: data/repos.json, data/traffic/<repo>.json, data/daily/<date>.json
and the generated README.md dashboard.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import subprocess
import sys

OWNER = "rbalage"
ROOT = pathlib.Path(__file__).resolve().parent
DATA = ROOT / "data"
TRAFFIC_DIR = DATA / "traffic"
DAILY_DIR = DATA / "daily"


def gh(path: str):
    """GET a GitHub API path, returning (json, error_string)."""
    proc = subprocess.run(
        ["gh", "api", "-H", "Accept: application/vnd.github+json", path],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        return None, (proc.stderr or proc.stdout).strip()
    try:
        return json.loads(proc.stdout), None
    except json.JSONDecodeError as exc:
        return None, f"invalid JSON: {exc}"


def gh_pages(path: str, per_page: int = 100, max_pages: int = 20):
    """GET a paginated list endpoint, returning (items, error_string)."""
    items = []
    sep = "&" if "?" in path else "?"
    for page in range(1, max_pages + 1):
        batch, err = gh(f"{path}{sep}per_page={per_page}&page={page}")
        if err:
            return None, err
        if not isinstance(batch, list):
            return None, "unexpected response (not a list)"
        items.extend(batch)
        if len(batch) < per_page:
            break
    return items, None


def traffic_denied(err: str) -> bool:
    text = (err or "").lower()
    return any(
        token in text
        for token in (
            "403",
            "resource not accessible",
            "must have push access",
            "not accessible",
        )
    )


def load_json(path: pathlib.Path, default):
    try:
        return json.loads(path.read_text())
    except Exception:
        return default


def write_json(path: pathlib.Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n")


def clean_int(value) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0


def collect_repo(repo: dict, previous: dict, now: dt.datetime, traffic_state: dict):
    """Collect one repository snapshot."""
    name = repo["name"]
    full = f"{OWNER}/{name}"
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")

    releases, rel_err = gh_pages(f"repos/{full}/releases")
    assets = []
    if releases is not None:
        for rel in releases:
            for asset in rel.get("assets", []):
                assets.append(
                    {
                        "release": rel.get("tag_name"),
                        "name": asset.get("name"),
                        "size": clean_int(asset.get("size")),
                        "downloads": clean_int(asset.get("download_count")),
                    }
                )

    entry = {
        "name": name,
        "fork": bool(repo.get("fork")),
        "archived": bool(repo.get("archived")),
        "has_pages": bool(repo.get("has_pages")),
        "homepage": repo.get("homepage") or "",
        "description": repo.get("description") or "",
        "stars": clean_int(repo.get("stargazers_count")),
        "forks": clean_int(repo.get("forks_count")),
        "open_issues": clean_int(repo.get("open_issues_count")),
        "created_at": repo.get("created_at"),
        "pushed_at": repo.get("pushed_at"),
        "releases": len(releases) if releases is not None else None,
        "assets": assets,
        "downloads_total": sum(a["downloads"] for a in assets),
        "collected_at": stamp,
    }
    if rel_err:
        entry["releases_error"] = rel_err[:240]

    traffic = None
    if traffic_state["ok"]:
        views, views_err = gh(f"repos/{full}/traffic/views")
        if views_err:
            if traffic_denied(views_err):
                traffic_state["ok"] = False
                traffic_state["note"] = views_err[:240]
            else:
                entry["traffic_error"] = views_err[:240]
        else:
            clones, clones_err = gh(f"repos/{full}/traffic/clones")
            if clones_err:
                if traffic_denied(clones_err):
                    traffic_state["ok"] = False
                    traffic_state["note"] = clones_err[:240]
                else:
                    entry["traffic_error"] = clones_err[:240]
            else:
                refs, refs_err = gh(f"repos/{full}/traffic/popular/referrers")
                paths, paths_err = gh(f"repos/{full}/traffic/popular/paths")
                store_path = TRAFFIC_DIR / f"{name}.json"
                store = load_json(store_path, {"days": {}})
                days = store.get("days", {})
                for bucket in views.get("views", []):
                    day = (bucket.get("timestamp") or "")[:10]
                    if day:
                        slot = days.setdefault(
                            day,
                            {"views": 0, "view_uniques": 0, "clones": 0, "clone_uniques": 0},
                        )
                        slot["views"] = clean_int(bucket.get("count"))
                        slot["view_uniques"] = clean_int(bucket.get("uniques"))
                for bucket in clones.get("clones", []):
                    day = (bucket.get("timestamp") or "")[:10]
                    if day:
                        slot = days.setdefault(
                            day,
                            {"views": 0, "view_uniques": 0, "clones": 0, "clone_uniques": 0},
                        )
                        slot["clones"] = clean_int(bucket.get("count"))
                        slot["clone_uniques"] = clean_int(bucket.get("uniques"))
                store["days"] = days
                write_json(store_path, store)
                traffic = {
                    "updated_at": stamp,
                    "views_14d": clean_int(views.get("count")),
                    "views_uniques_14d": clean_int(views.get("uniques")),
                    "clones_14d": clean_int(clones.get("count")),
                    "clones_uniques_14d": clean_int(clones.get("uniques")),
                    "views_total": sum(clean_int(d.get("views")) for d in days.values()),
                    "clones_total": sum(clean_int(d.get("clones")) for d in days.values()),
                    "referrers": [
                        {
                            "referrer": item.get("referrer"),
                            "count": clean_int(item.get("count")),
                            "uniques": clean_int(item.get("uniques")),
                        }
                        for item in (refs if isinstance(refs, list) else [])[:25]
                    ],
                    "paths": [
                        {
                            "path": item.get("path"),
                            "title": item.get("title"),
                            "count": clean_int(item.get("count")),
                            "uniques": clean_int(item.get("uniques")),
                        }
                        for item in (paths if isinstance(paths, list) else [])[:25]
                    ],
                }
                if refs_err or paths_err:
                    entry["traffic_detail_error"] = (refs_err or paths_err or "")[:160]

    if traffic is None:
        # Keep the last known traffic snapshot when the token cannot read it.
        carried = previous.get("traffic")
        if carried:
            traffic = carried
            entry["traffic_carried"] = True
    if traffic is not None:
        entry["traffic"] = traffic
        worst = (traffic.get("updated_at") or "")[:10]
        traffic_state["latest_success"] = max(traffic_state["latest_success"], worst)
    return entry


def fmt(value) -> str:
    if value is None:
        return "—"
    return f"{clean_int(value):,}"


def render_readme(repos: dict, now: dt.datetime, traffic_note: str) -> str:
    stamp = now.strftime("%Y-%m-%d %H:%M UTC")
    projects = [r for r in repos.values() if not r["fork"]]
    forks = [r for r in repos.values() if r["fork"]]
    projects.sort(
        key=lambda r: (
            -clean_int(r.get("downloads_total")),
            -clean_int((r.get("traffic") or {}).get("views_14d")),
            r["name"].lower(),
        )
    )
    forks.sort(key=lambda r: (-clean_int((r.get("traffic") or {}).get("clones_14d")), r["name"].lower()))

    lines = [
        "# Public GitHub stats",
        "",
        f"Usage snapshot for **{OWNER}**'s public repositories — updated **{stamp}**.",
        "",
        "Collected from the GitHub REST API by [`collect.py`](collect.py) and refreshed daily.",
        "",
    ]

    def traffic_value(repo, key):
        return (repo.get("traffic") or {}).get(key)

    lines += [
        "## Projects",
        "",
        "| Repository | Stars | Forks | Downloads | Views (14d) | Visitors (14d) | Clones (14d) | Cloners (14d) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for repo in projects:
        tr = repo.get("traffic")
        name = repo["name"]
        lines.append(
            "| [{name}](https://github.com/{owner}/{name}) | {stars} | {forks} | {dl} | {v} | {vu} | {c} | {cu} |".format(
                name=name,
                owner=OWNER,
                stars=fmt(repo.get("stars")),
                forks=fmt(repo.get("forks")),
                dl=fmt(repo.get("downloads_total")) if repo.get("releases") else "—",
                v=fmt(traffic_value(repo, "views_14d")) if tr else "—",
                vu=fmt(traffic_value(repo, "views_uniques_14d")) if tr else "—",
                c=fmt(traffic_value(repo, "clones_14d")) if tr else "—",
                cu=fmt(traffic_value(repo, "clones_uniques_14d")) if tr else "—",
            )
        )
    total_stars = sum(clean_int(r.get("stars")) for r in projects)
    total_forks = sum(clean_int(r.get("forks")) for r in projects)
    total_dl = sum(clean_int(r.get("downloads_total")) for r in projects if r.get("releases") is not None)
    total_views = sum(clean_int(traffic_value(r, "views_14d")) for r in projects)
    total_clones = sum(clean_int(traffic_value(r, "clones_14d")) for r in projects)
    lines += [
        f"| **Total** | **{total_stars}** | **{total_forks}** | **{total_dl:,}** | **{total_views:,}** | | **{total_clones:,}** | |",
        "",
    ]

    if forks:
        lines += [
            "## Forks",
            "",
            "| Repository | Views (14d) | Visitors (14d) | Clones (14d) | Cloners (14d) |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
        for repo in forks:
            tr = repo.get("traffic")
            name = repo["name"]
            lines.append(
                "| [{name}](https://github.com/{owner}/{name}) | {v} | {vu} | {c} | {cu} |".format(
                    name=name,
                    owner=OWNER,
                    v=fmt(traffic_value(repo, "views_14d")) if tr else "—",
                    vu=fmt(traffic_value(repo, "views_uniques_14d")) if tr else "—",
                    c=fmt(traffic_value(repo, "clones_14d")) if tr else "—",
                    cu=fmt(traffic_value(repo, "clones_uniques_14d")) if tr else "—",
                )
            )
        lines.append("")

    referrers = {}
    for repo in projects:
        for item in (repo.get("traffic") or {}).get("referrers", []):
            key = item.get("referrer") or "direct"
            referrers[key] = referrers.get(key, 0) + clean_int(item.get("count"))
    top_referrers = sorted(referrers.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
    if top_referrers:
        lines += [
            "## Top referrers (projects, 14 days)",
            "",
            "| Referrer | Visits |",
            "| --- | ---: |",
        ]
        for name, count in top_referrers:
            lines.append(f"| {name} | {count:,} |")
        lines.append("")

    lines += [
        "## Notes",
        "",
        "- **Downloads** are GitHub release asset `download_count` totals; replacing an asset resets its counter.",
        "- **Views / cloners** are the repository page traffic from GitHub's traffic API (rolling 14-day window). They do not include visitors to GitHub Pages sites.",
        "- **Clones** include CI jobs, mirrors and automation, so they are not a count of users.",
        "- Traffic needs a token with `Administration: read` (or `repo`). In GitHub Actions, add a fine-grained PAT as the `STATS_TOKEN` secret to refresh traffic in the cloud; otherwise the last known traffic snapshot is kept and only public data (releases, stars) is refreshed.",
        "- The collector runs daily on the maintainer's Mac via `update.sh` (launchd). `.github/collect.yml.example` is an optional GitHub Actions workflow: copy it to `.github/workflows/collect.yml` (needs a token with `workflow` scope) and add a `STATS_TOKEN` secret for cloud traffic collection.",
        "",
    ]
    if traffic_note:
        lines += [f"_Last run note: traffic API unavailable with this token ({traffic_note})._", ""]
    return "\n".join(lines)


def main() -> int:
    now = dt.datetime.now(dt.timezone.utc)
    today = now.strftime("%Y-%m-%d")

    repos, err = gh_pages(f"users/{OWNER}/repos?type=owner&sort=pushed")
    if err:
        print(f"error: cannot list repositories: {err}", file=sys.stderr)
        return 1
    repos = [r for r in repos if not r.get("private")]
    repos.sort(key=lambda r: r["name"].lower())

    previous_doc = load_json(DATA / "repos.json", {})
    previous = previous_doc.get("repos", {}) if isinstance(previous_doc, dict) else {}
    traffic_state = {"ok": True, "note": "", "latest_success": ""}

    collected = {}
    for repo in repos:
        col = collect_repo(repo, previous.get(repo["name"], {}), now, traffic_state)
        collected[repo["name"]] = col

    # If traffic access dropped after a few successful repos, carry what exists
    # in previous data for the rest and remember the last successful timestamp.
    traffic_updated = traffic_state["latest_success"]
    if not traffic_state["ok"]:
        for name, entry in collected.items():
            if "traffic" not in entry and name in previous and previous[name].get("traffic"):
                entry["traffic"] = previous[name]["traffic"]
                entry["traffic_carried"] = True
            if entry.get("traffic"):
                worst = (entry["traffic"].get("updated_at") or "")[:10]
                traffic_updated = max(traffic_updated, worst)

    # Drop internal markers from the published snapshot.
    for entry in collected.values():
        entry.pop("traffic_carried", None)

    out = {
        "owner": OWNER,
        "collected_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "traffic_updated_at": traffic_updated or None,
        "repos": collected,
    }
    write_json(DATA / "repos.json", out)

    daily = {}
    for name, entry in collected.items():
        tr = entry.get("traffic") or {}
        daily[name] = {
            "stars": clean_int(entry.get("stars")),
            "forks": clean_int(entry.get("forks")),
            "downloads_total": clean_int(entry.get("downloads_total")),
            "views_14d": clean_int(tr.get("views_14d")),
            "views_uniques_14d": clean_int(tr.get("views_uniques_14d")),
            "clones_14d": clean_int(tr.get("clones_14d")),
            "clones_uniques_14d": clean_int(tr.get("clones_uniques_14d")),
            "views_total": clean_int(tr.get("views_total")),
            "clones_total": clean_int(tr.get("clones_total")),
        }
    write_json(DAILY_DIR / f"{today}.json", {"date": today, "collected_at": out["collected_at"], "repos": daily})

    readme = render_readme(collected, now, "" if traffic_state["ok"] else traffic_state["note"])
    (ROOT / "README.md").write_text(readme)

    total_projects = sum(1 for r in collected.values() if not r["fork"])
    total_downloads = sum(
        clean_int(r.get("downloads_total")) for r in collected.values() if not r["fork"] and r.get("releases") is not None
    )
    total_views = sum(clean_int((r.get("traffic") or {}).get("views_14d")) for r in collected.values() if not r["fork"])
    print(
        f"collected {len(collected)} public repos ({total_projects} projects): "
        f"downloads={total_downloads}, views_14d={total_views}, traffic_ok={traffic_state['ok']}"
    )
    if not traffic_state["ok"]:
        print(f"traffic unavailable with this token: {traffic_state['note']}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
