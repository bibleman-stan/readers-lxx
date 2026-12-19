# Septuagint reader: Claude Code instructions

lxx-reader.com shows the Greek Old Testament divided into lines, with Brenton's English.

## What governs the work

- **One plan covers all five readers** (Stan, 2026-12-19, m222): `atu-nlp-wiki/admin/rebuild-plan.md`. What still holds
  from earlier rulings is in `atu-nlp-wiki/admin/rulings-in-force.md`.
- **The pages now online stay as they are** until a replacement is checked and Stan approves it.
- **The old line rules, overrides, holds and adjudications govern nothing in the rebuild.** The old programs stay only
  where the online edition needs them.
- The rebuild has two products: automated layers, each a named, published method run by a program on one fixed text, and
  Stan's edition, made by hand. No program fills in, corrects or scores Stan's edition.
- **Everything that stays has to be justified,** and a change carries its documentation with it.

## Who does what

| Who | Does |
|---|---|
| **This repo** | the website: pages, display, what gets published |
| **CodPipe** (Codex, `atu-pipeline`) | the computing: checking editions, word numbers, parses, Text-Fabric, layers |
| **ClWiki** (`atu-nlp-wiki`) | research, how results are evaluated, the plan |
| **ClAM** (`atu-method`) | advice on method and source; decisions, open and made |
| **CodAM** (Codex) | leads the clean-up, challenges designs |

A display fault is fixed here. A fault in the data goes to CodPipe. Never change the words
or a supplied division to repair the display.

Still open for this reader: which methods fit it, and the parts no treebank covers.

## The edition now online

| What | Where |
|---|---|
| Greek lines; Brenton's English | `data/text-files/v1.5/grk/`, `data/text-files/v1.5/eng-brenton/` |
| makes those line files | `5-machinery/scripts/build_content.py` |
| turns them into pages | `5-machinery/scripts/build_books.py`, which writes `books/` |
| what gets published | `.github/site-files.txt`; a file the site needs must be on it |
| where the lines of Exodus to Malachi came from | `2-evidence/projection-v1/` |
| sources and their terms | `README.md`, `3-project/SUBSTRATE-INVENTORY.md` |

Genesis and Ruth rest on a hand-made Greek treebank. The other 37 books were divided by carrying Hebrew syntax over to
the Greek, and their divisions have not been checked as Greek. Say so wherever the method is described. Hebrew syntax
carried over is a lead, never proof about the Greek.

## Rules

- **This repository is public.** Commit only what may be given out. Restricted sources stay in `private/`, which is not committed. Keep every license, credit and source declaration.
- Before a push, look at every commit it would send and what it changes on the site. After it, compare the live page with what you meant to publish.
- Remove an old program only after checking what calls it. Never delete untracked or private files in a clean-up.
- **CATSS** may be used for noncommercial work only, with credit to Kraft, Tov and CCAT, and it requires a signed user declaration. Stan confirmed on 2026-12-19 that it was sent.
- This repo has no commit hook. Check the built pages by hand before a push. The site keeps copies in the browser (`sw.js`), so look at it both fresh and as a returning visitor.
- Never `--no-verify` without Stan saying so.
- The words on the site are for readers: no internal terms such as "gold", "v1.5" or "substrate".
- Before acting on a decision made in another repo, read it there. Open decisions: `atu-method/method-pending-decisions.md`; made: `atu-method/method-decision-log.md`.
