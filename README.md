# Riverbend Community Library (demo staff app)

A small, fictional library catalogue site used as a second test app. Public, no login, read-only, all data synthetic and generated deterministically from record ids (no randomness, no clock). Nothing is ever stored; the form only shows a client-side confirmation and the server answers 405 to any non-GET request.

## Live site

https://snehilvukkusila-ops.github.io/library/ (the same pages, saved as plain files under `/library`)

## Run

Needs Python 3.8+ only (standard library, no installs).

    python server.py 8111      # then open http://localhost:8111/

## Routes (real URLs, server-rendered; vanilla JS adds tabs, filters, sorting, dialogs)

| Route | What it is |
|---|---|
| `/` | Dashboard with 4 tabs: Today, Due soon, Holds ready, Events |
| `/titles` | Catalogue list (40 rows): search, category, branch, "available now", sort |
| `/titles/<1-40>` | Title detail, 5 tabs: Overview, Copies, Holds, Reviews, History; "Place a hold" modal |
| `/members` | Member list (36 rows): search, status, branch, sort |
| `/members/<1-36>` | Member detail, 4 tabs: Profile, Loans, Fines, Notes; "Renew all loans" confirm |
| `/titles/new` | Add-title form, submit disabled until valid, never persists |
| `/branches` | Branch table |
| `/settings` | Toggles and a Reset button (confirm dialog); not persisted |
| `/help` | Help and about |

## Which records have data (the rest show an empty state)

Titles: Copies when id is odd; Holds when id mod 4 is 1 or 2; Reviews when id mod 4 is 0 or 1; History when id mod 6 is 0, 1 or 2 (ids 1, 13, 25, 37 are rich on every tab). Overview is always filled.

Members: Loans when id is even; Fines when id mod 4 is 0 or 3; Notes when id mod 4 is 0 or 1 (ids 4, 8, ... 36 are rich on every tab). Profile is always filled.

## Intentional UX details

Disabled "Place a hold" (a copy is on the shelf) and "Renew all loans" (nothing on loan), each with the reason beside it; an empty state per tab; inline validation messages (the ISBN must be 13 digits); confirm dialogs.

## Layout

`server.py` routes and HTML, `data.py` synthetic data, `static/` CSS and JS.
