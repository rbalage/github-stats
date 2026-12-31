# Public GitHub stats

Usage snapshot for **rbalage**'s public repositories — updated **2026-12-31 08:15 UTC**.

Collected from the GitHub REST API by [`collect.py`](collect.py) and refreshed daily.

## Projects

| Repository | Stars | Forks | Downloads | Views (14d) | Visitors (14d) | Clones (14d) | Cloners (14d) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [mkb-global](https://github.com/rbalage/mkb-global) | 11 | 1 | 289 | 251 | 71 | 55 | 47 |
| [prism](https://github.com/rbalage/prism) | 1 | 1 | 52 | 14 | 6 | 472 | 158 |
| [macscope](https://github.com/rbalage/macscope) | 0 | 0 | 16 | 5 | 4 | 43 | 30 |
| [macscope-blood](https://github.com/rbalage/macscope-blood) | 2 | 1 | 9 | 5 | 5 | 177 | 83 |
| [bloodbank](https://github.com/rbalage/bloodbank) | 0 | 0 | — | 72 | 17 | 318 | 153 |
| [homebrew-tap](https://github.com/rbalage/homebrew-tap) | 0 | 0 | — | 1 | 1 | 12 | 10 |
| [github-stats](https://github.com/rbalage/github-stats) | 0 | 0 | — | 0 | 0 | 58 | 36 |
| **Total** | **14** | **3** | **366** | **348** | | **1,135** | |

## Forks

| Repository | Views (14d) | Visitors (14d) | Clones (14d) | Cloners (14d) |
| --- | ---: | ---: | ---: | ---: |
| [fedora-aurora](https://github.com/rbalage/fedora-aurora) | 0 | 0 | 85 | 17 |
| [omarchy-mac-installer](https://github.com/rbalage/omarchy-mac-installer) | 0 | 0 | 76 | 37 |
| [awesome-blood](https://github.com/rbalage/awesome-blood) | 1 | 1 | 39 | 21 |
| [aurora-platform](https://github.com/rbalage/aurora-platform) | 0 | 0 | 32 | 20 |
| [omarchy-mac-pkgs](https://github.com/rbalage/omarchy-mac-pkgs) | 0 | 0 | 14 | 13 |
| [linux](https://github.com/rbalage/linux) | 1 | 1 | 11 | 10 |
| [omarchy](https://github.com/rbalage/omarchy) | 0 | 0 | 11 | 9 |
| [omarchy-pkgs](https://github.com/rbalage/omarchy-pkgs) | 0 | 0 | 9 | 8 |
| [speakersafetyd](https://github.com/rbalage/speakersafetyd) | 0 | 0 | 8 | 7 |

## Top referrers (projects, 14 days)

| Referrer | Visits |
| --- | ---: |
| Google | 62 |
| reddit.com | 34 |
| github.com | 18 |
| com.reddit.frontpage | 6 |
| search.brave.com | 5 |
| yandex.ru | 4 |
| Bing | 1 |
| bloodpkg.org | 1 |
| chatgpt.com | 1 |
| org.telegram.messenger | 1 |

## Notes

- **Downloads** are GitHub release asset `download_count` totals; replacing an asset resets its counter.
- **Views / cloners** are the repository page traffic from GitHub's traffic API (rolling 14-day window). They do not include visitors to GitHub Pages sites.
- **Clones** include CI jobs, mirrors and automation, so they are not a count of users.
- Traffic needs a token with `Administration: read` (or `repo`). In GitHub Actions, add a fine-grained PAT as the `STATS_TOKEN` secret to refresh traffic in the cloud; otherwise the last known traffic snapshot is kept and only public data (releases, stars) is refreshed.
- The collector runs daily on the maintainer's Mac via `update.sh` (launchd). `.github/collect.yml.example` is an optional GitHub Actions workflow: copy it to `.github/workflows/collect.yml` (needs a token with `workflow` scope) and add a `STATS_TOKEN` secret for cloud traffic collection.
