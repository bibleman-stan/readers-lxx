# Septuagint reader

[Open the reader](https://lxx-reader.com/)

## Edition and rebuild

The pages in [books](books/) preserve the existing edition. See the
[publication list](.github/site-files.txt) for the files the site serves.

Under [m222](https://github.com/bibleman-stan/atu-method/blob/main/method-decision-log.md),
the five readers share a computational pipeline and documentation. Each
automated view follows its named method on a specific edition of the text.
Stan's hand-curated edition is separate. No old line decision automatically
changes either one. Keep the deployed pages intact until a replacement is
verified and approved. Earlier implementation details are available at
Git tag `before-clean-slate-2026-12-19`.

The existing Greek edition includes an English comparison. Hebrew
alignment can inform research on the Greek. A projected dependency
requires separate verification against the Greek wording.

## Historical source leads

This table records research leads for the earlier build. Verify the
edition, coverage and terms before reuse. Preserve attribution and any
required source declarations, including those for CATSS where applicable.

| Resource | Provides | License (verify) | Format | Status |
|---|---|---|---|---|
| **CATSS** (via CenterBLC TF, fallback codykingham TF) | morphologically-tagged Rahlfs LXX | CATSS non-comm + declaration | Text-Fabric | morphology base |
| **UD Ancient Greek-PTNK** | hand-tagged syntax for PARTS of LXX (Codex Alexandrinus portions) | check | CoNLL-U | gold layer (partial) |
| **CATSS parallel × BHSA** | project Hebrew syntax→Greek for Hebrew-source books (Gen, Pss, Isa…) | CATSS | alignment | the unique asset (GIGO-cautioned) |
| **Diorisis** (820 texts, ~10M words, incl. LXX) | clean big-corpus background; permissive | CC BY 4.0 | XML / duckdb | background |
| Stanza / odyCy | mechanical parser | open | CoNLL-U | parser |
| **CCAT gopher** (`ccat.sas.upenn.edu/gopher/text/religion/biblical/`) | LXX morphology + the CATSS Hebrew-Greek parallel + NETS English | CATSS | text | **AT-RISK — MIRROR EARLY** |
| Context-Fabric `cfabric-mcp` | lets Claude query TF corpora natively (MCP) | open | MCP | tooling (eval) |

**Hard cases:** books w/ no Hebrew source (Wisdom, 2 Macc) AND outside UD-PTNK → scope out of
v1, or accept documented model-output syntax. Poetic books (Pss/Job/Prov) = highest oversight.
