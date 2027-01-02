# Public GitHub stats

Usage snapshot for **rbalage**'s public repositories — updated **2027-01-02 08:15 UTC**.

Collected from the GitHub REST API by [`collect.py`](collect.py) and refreshed daily.

## Projects

| Repository | Stars | Forks | Downloads | Views (14d) | Visitors (14d) | Clones (14d) | Cloners (14d) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [mkb-global](https://github.com/rbalage/mkb-global) | 11 | 1 | 326 | 286 | 81 | 62 | 53 |
| [prism](https://github.com/rbalage/prism) | 2 | 0 | 75 | 15 | 7 | 609 | 199 |
| [macscope](https://github.com/rbalage/macscope) | 0 | 0 | 16 | 5 | 4 | 45 | 31 |
| [macscope-blood](https://github.com/rbalage/macscope-blood) | 2 | 0 | 9 | 6 | 6 | 238 | 119 |
| [bloodbank](https://github.com/rbalage/bloodbank) | 0 | 0 | — | 88 | 27 | 424 | 213 |
| [github-stats](https://github.com/rbalage/github-stats) | 0 | 0 | — | 0 | 0 | 108 | 59 |
| [homebrew-tap](https://github.com/rbalage/homebrew-tap) | 0 | 0 | — | 0 | 0 | 10 | 8 |
| **Total** | **15** | **1** | **426** | **400** | | **1,496** | |

## Forks

| Repository | Views (14d) | Visitors (14d) | Clones (14d) | Cloners (14d) |
| --- | ---: | ---: | ---: | ---: |
| [fedora-aurora](https://github.com/rbalage/fedora-aurora) | 0 | 0 | 96 | 23 |
| [omarchy-mac-installer](https://github.com/rbalage/omarchy-mac-installer) | 0 | 0 | 91 | 45 |
| [awesome-blood](https://github.com/rbalage/awesome-blood) | 1 | 1 | 48 | 24 |
| [omarchy-mac-pkgs](https://github.com/rbalage/omarchy-mac-pkgs) | 0 | 0 | 40 | 26 |
| [aurora-platform](https://github.com/rbalage/aurora-platform) | 0 | 0 | 32 | 20 |
| [linux](https://github.com/rbalage/linux) | 1 | 1 | 11 | 10 |
| [omarchy](https://github.com/rbalage/omarchy) | 0 | 0 | 11 | 9 |
| [omarchy-pkgs](https://github.com/rbalage/omarchy-pkgs) | 0 | 0 | 9 | 8 |
| [speakersafetyd](https://github.com/rbalage/speakersafetyd) | 0 | 0 | 8 | 7 |

## Top referrers (projects, 14 days)

| Referrer | Visits |
| --- | ---: |
| Google | 67 |
| reddit.com | 40 |
| github.com | 23 |
| com.reddit.frontpage | 7 |
| search.brave.com | 5 |
| yandex.ru | 4 |
| chatgpt.com | 2 |
| Bing | 1 |
| bloodpkg.org | 1 |
| org.telegram.messenger | 1 |

## Notes

- **Downloads** are GitHub release asset `download_count` totals; replacing an asset resets its counter.
- **Views / cloners** are the repository page traffic from GitHub's traffic API (rolling 14-day window). They do not include visitors to GitHub Pages sites.
- **Clones** include CI jobs, mirrors and automation, so they are not a count of users.
- Traffic needs a token with `Administration: read` (or `repo`). In GitHub Actions, add a fine-grained PAT as the `STATS_TOKEN` secret to refresh traffic in the cloud; otherwise the last known traffic snapshot is kept and only public data (releases, stars) is refreshed.
- The collector runs daily on the maintainer's Mac via `update.sh` (launchd). `.github/collect.yml.example` is an optional GitHub Actions workflow: copy it to `.github/workflows/collect.yml` (needs a token with `workflow` scope) and add a `STATS_TOKEN` secret for cloud traffic collection.
