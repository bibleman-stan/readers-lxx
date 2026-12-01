# Septuagint (LXX) Reader — Claude Code Instructions

**Work here. Do not hand off.** (Until 2026-11-30 this file told sessions to hand
off to a user-home orchestrator at `C:\Users\bibleman\`; that orchestrator was
retired in the 2026-06-28 repo-autonomy reorganization and no longer exists.)

**STATUS: substrate-assembly phase. NO ATU/sense-line work until the Greek textual fabric
reaches parity** (see `README.md` + `~/repos/atu-method/3-implementation/substrate.md` — the Textual Fabric Doctrine). Fabric first.

> **What is actually deployed (verified 2026-11-30 — the status line above is kept verbatim, but it predates the deploy):** lxx-reader.com is **live with v1.5 ATU lines** for the whole Protestant OT — Genesis + Ruth on gold syntax (UD_Ancient_Greek-PTNK, `f201d06`, 2026-05-29) and Exodus–Malachi (37 books) on **silver Hebrew-projection** (BHSA→CATSS→Greek, `b655507`, 2026-05-30). The projected books are exactly the "candidate, not gold" case the GIGO guardrail below describes. Whether the status line or the deploy is the intended state is Stan's call; see `atu-method/2-evidence/deployment-status.md`.

**Substrate ACQUIRED 2026-05-27 (PARTIAL):** `CenterBLC/LXX` = full Rahlfs-1935 **gold morphology** in Text-Fabric; `UD_Ancient_Greek-PTNK` = **gold syntax for Genesis+Ruth ONLY** (the only LXX syntax treebank in existence); UD-Greek PROIEL/Perseus (calibration). Plus **CATSS mirrored** (lxxmorph 67 files + LXX↔MT parallel 51 files) from the at-risk 1994 server. All at `readers-lxx/private/substrate/` (this repo's gitignored folder — relocated 2026-05-27 from the shared `biblical-corpora/` container, "each project gets its intuitive data"). So LXX = gold morph corpus-wide, gold *syntax* only for a sample — between BoFM (none) and Vulgate (full gold). Inventories: `3-project/SUBSTRATE-INVENTORY.md` + `4-process/TOOLING-TEXTFABRIC.md`.

- What this is: a colometric ATU reading edition of the Septuagint. Sibling to
  readers-tanakh/gnt/bofm/vulgate.
- Substrate plan + resource inventory + the hybrid pipeline: `README.md`.
- LXX is the **thinnest-syntax** corpus (no BHSA-equivalent). Its unique asset: CATSS word-aligns
  LXX↔BHS, so BHSA syntax can be **projected** onto the Greek for Hebrew-source books — but that
  projection is the GIGO trap below, not gold.
- The method is a **Container, not an Originator** — it organizes what the fabric supports;
  fabric quality bounds the claims.
- GIGO guardrail (BoFM-2026-05-27 lesson): a source-language-anchored projection (CATSS×BHSA →
  Greek) is a candidate, NOT target gold; validate each projected break on the Greek
  bidirectional ATU test.
- License gate: CATSS is non-commercial-OK + requires a user declaration + attribution
  (Kraft/Tov/CCAT). This program is non-commercial → clear. The CCAT gopher source is at-risk —
  mirror early. This file recorded *"Stan to send the CATSS courtesy declaration (R. Kraft d.2023 —
  confirm current steward)"*; nothing records whether it was sent. If it is still owed, it
  belongs in `atu-method/Pending-Decisions.md`, not here.

## Where to look

| For | Go to |
|---|---|
| **decisions waiting on Stan** | `atu-method/Pending-Decisions.md` — this repo has no queue of its own; tag the entry *lxx* |
| what is live, per reader | `atu-method/2-evidence/deployment-status.md` |
| cross-corpus method | `atu-method/00-start-here.md`, `atu-method/1-method/framework.md`, `atu-method/3-implementation/substrate.md` |
| build | `5-machinery/scripts/build_books.py`; the live layer is `data/text-files/v1.5/` (+ Brenton English) |
| deploy | GitHub Actions publishes only the paths in `.github/site-files.txt` (since 2026-11-30) |
| projection provenance (README + stats) and the Genesis/Ruth projection kept as the comparison against gold — Exodus–Malachi was promoted to `data/text-files/v1.5/grk/` (2026-12-01) | `2-evidence/projection-v1/` |

**No commit gate exists in this repo** — no pre-commit hook. The one validator, `validate_tf.py` (a Text-Fabric build check), runs only by hand.

## History

A hand-off stub from 2026-05-27 until 2026-11-30, rewritten under atu-method
decision m17. Substrate and guardrail text above is unchanged.
