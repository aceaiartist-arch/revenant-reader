# Revenant Reader

A tiny local read-later shelf. Own code, Python 3 standard library only, no account, no server, no cloud. Inspired by dead read-later tools; not affiliated with any of them.

## Run
```
python3 revenant.py add article.html --tag calm
python3 revenant.py add https://example.com/some-article --tag tech
python3 revenant.py list
python3 revenant.py search "quiet shelf"
python3 revenant.py import-pocket pocket-export.html
python3 revenant.py export library.md
python3 tests/test_revenant.py
```
Your library is `library.json` beside the script; export is plain Markdown you own. Delete the folder and it's gone — nothing phones home.

## Trust table
| Promise | How |
|---|---|
| Import | Pocket export HTML: titles/tags/dates kept, duplicates counted and skipped, 0 deleted, accounting printed |
| Export | Plain Markdown + `library.json`, anytime, no account |
| Shutdown pledge | There is no server to shut down. It runs on your machine or not at all |
| Dead links | Graded tombstones (`tombstones` command), never fake content |
| Recap | `recap` picks 7 to revive, lets the rest rest |

Extraction order: own parser first ($0), nothing phones home.

## Limits (honest)
No sync, no mobile app, no recommendations, no Kobo flow. Extraction is a small built-in cleaner, not a full readability engine. Pocket import keeps titles/tags/dates from an export file you already have; it cannot recover deleted libraries.
