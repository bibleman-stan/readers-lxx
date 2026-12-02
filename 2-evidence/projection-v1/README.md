# LXX projection-v1 — Hebrew-projected ATU substrate

**Generated 2026-05-30. PROMOTED for Exodus–Malachi:** those 875 chapters are byte-identical to the published `data/text-files/v1.5/grk/` (checked 2026-12-01 at `readers-lxx@c671536`) and were removed from this folder that day (Stan: *"do the middle option"*) so the published text has one copy. **Genesis and Ruth** were replaced in the published text by gold, so their projection output is kept here (`01-genesis/`, `08-ruth/`) as the comparison of projection against gold. This folder is now the provenance record of how the published Exodus–Malachi Greek was made (this README + `projection_stats.json`); the numbers below describe the full 2026-05-30 run.

This directory holds per-chapter ATU partition files for the 39 Protestant OT books of
the Septuagint (Rahlfs-1935), produced by the validated CATSS×Macula-Hebrew Greek-projection
pipeline. The projection logic is unchanged from the Gen+Ruth proof-of-concept that ran at
`C:/tmp/lxx_projection/` (see `pipeline.py` + `verse_scores.json`); this run scales it to
all Hebrew-source OT books.

## Quick numbers

- **Files written**: 929 chapter files
- **Verses written**: 22,959
- **ATU lines written**: 67,223
- **Mean ATUs/verse**: 2.93
- **CATSS-aligned verses**: 21,770 / 22,959 = **94.8%**
- **Verses with NO CATSS alignment**: 1,189 (5.2%, default-rendered as single ATU per verse)

## What the pipeline does

For each LXX verse:

1. **Substrate-A — CenterBLC LXX TF (Rahlfs-1935)** supplies the canonical Greek word stream
   per `(book, chap, verse, position)`.
2. **Substrate-B — CATSS MT-LXX parallel (Tov-Polak)** supplies word-by-word alignment lines
   between the Masoretic Text and the Greek. Each CATSS line is one MT-side ↔ LXX-side
   "alignment unit."
3. **Substrate-C — Macula-Hebrew lowfat** supplies gold clause-atom boundaries on the Hebrew
   side (leaf `<wg class="cl">` nodes, with coordination wrappers descended through).
4. **Projection**: For each LXX word, find its CATSS alignment line → find the MT words in
   that line → look up the Macula clause-atom they belong to → assign the LXX word to that
   projected atom index. Adjacent words sharing an atom collapse into a single ATU line.

This is a **candidate substrate**, not target gold per the GIGO guardrail (CLAUDE.md):
projected breaks need bidirectional-ATU validation on Greek before they're authoritative.
The validation report (Gen+Ruth, gold = UD_Ancient_Greek-PTNK) is at
`C:/tmp/lxx_projection/verse_scores.json` — cardinality-match 44.5% (Gen) / 37.6% (Ruth),
mean per-gold Jaccard ~0.70.

## File format

Mirrors the deployed Tanakh format (`readers-tanakh/data/text-files/v2/heb/`):

```
1:1
ἐν ἀρχῇ ἐποίησεν ὁ θεὸς τὸν οὐρανὸν καὶ τὴν γῆν

1:2
ἡ δὲ γῆ ἦν ἀόρατος καὶ ἀκατασκεύαστος καὶ
σκότος ἐπάνω τῆς ἀβύσσου καὶ
πνεῦμα θεοῦ ἐπεφέρετο ἐπάνω τοῦ ὕδατος
```

Verse header `chap:verse` on its own line, one ATU line per text line, blank line between
verses.

## Per-book stats

| # | book | LXX verses | CATSS aligned | coverage | files | ATU lines | ATU/verse |
|---|------|-----------:|--------------:|---------:|------:|----------:|----------:|
| 1 | genesis | 1531 | 1531 | 100.0% | 50 | 4955 | 3.24 |
| 2 | exodus | 1163 | 1163 | 100.0% | 40 | 3302 | 2.84 |
| 3 | leviticus | 859 | 859 | 100.0% | 27 | 2480 | 2.89 |
| 4 | numbers | 1287 | 1287 | 100.0% | 36 | 3140 | 2.44 |
| 5 | deuteronomy | 959 | 957 | 99.8% | 34 | 2803 | 2.92 |
| 6 | joshua | 643 | 642 | 99.8% | 24 | 1725 | 2.68 |
| 7 | judges | 618 | 618 | 100.0% | 21 | 2380 | 3.85 |
| 8 | ruth | 85 | 85 | 100.0% | 4 | 372 | 4.38 |
| 9 | 1samuel | 772 | 772 | 100.0% | 31 | 3121 | 4.04 |
| 10 | 2samuel | 695 | 695 | 100.0% | 24 | 2623 | 3.77 |
| 11 | 1kings | 756 | 742 | 98.1% | 22 | 2391 | 3.16 |
| 12 | 2kings | 719 | 719 | 100.0% | 25 | 2743 | 3.82 |
| 13 | 1chronicles | 930 | 930 | 100.0% | 29 | 2090 | 2.25 |
| 14 | 2chronicles | 821 | 821 | 100.0% | 36 | 2564 | 3.12 |
| 15 | ezra | 280 | 280 | 100.0% | 10 | 605 | 2.16 |
| 16 | nehemiah | 392 | 391 | 99.7% | 13 | 962 | 2.45 |
| 17 | esther | 164 | 164 | 100.0% | 10 | 462 | 2.82 |
| 18 | job | 1069 | 1069 | 100.0% | 42 | 2561 | 2.40 |
| 19 | psalms | 2526 | 1740 | **68.9%** | 150 | 4534 | 1.79 |
| 20 | proverbs | 891 | 753 | 84.5% | 31 | 1807 | 2.03 |
| 21 | ecclesiastes | 222 | 222 | 100.0% | 12 | 716 | 3.23 |
| 22 | songofsongs | 117 | 117 | 100.0% | 8 | 401 | 3.43 |
| 23 | isaiah | 1289 | 1289 | 100.0% | 66 | 4773 | 3.70 |
| 24 | jeremiah | 1298 | 1120 | **86.3%** | 52 | 3617 | 2.79 |
| 25 | lamentations | 150 | 150 | 100.0% | 5 | 454 | 3.03 |
| 26 | ezekiel | 1267 | 1265 | 99.8% | 48 | 4411 | 3.48 |
| 27 | daniel | 406 | 339 | **83.5%** | 12 | 1230 | 3.03 |
| 28 | hosea | 197 | 197 | 100.0% | 14 | 732 | 3.72 |
| 29 | joel | 73 | 73 | 100.0% | 4 | 277 | 3.79 |
| 30 | amos | 146 | 146 | 100.0% | 9 | 564 | 3.86 |
| 31 | obadiah | 21 | 21 | 100.0% | 1 | 75 | 3.57 |
| 32 | jonah | 48 | 47 | 97.9% | 4 | 180 | 3.75 |
| 33 | micah | 105 | 105 | 100.0% | 7 | 388 | 3.70 |
| 34 | nahum | 47 | 47 | 100.0% | 3 | 186 | 3.96 |
| 35 | habakkuk | 56 | 56 | 100.0% | 3 | 218 | 3.89 |
| 36 | zephaniah | 53 | 53 | 100.0% | 3 | 199 | 3.75 |
| 37 | haggai | 38 | 38 | 100.0% | 2 | 128 | 3.37 |
| 38 | zechariah | 211 | 211 | 100.0% | 14 | 816 | 3.87 |
| 39 | malachi | 55 | 55 | 100.0% | 3 | 238 | 4.33 |

(Detailed numbers in `projection_stats.json`.)

## Where this substrate is strong

- **Pentateuch through Job, Ecclesiastes, Song, Isaiah, Lamentations, Ezekiel, the Twelve
  Minor Prophets**: CATSS coverage 98-100%, Macula clause-atom data complete. The
  projection acts on real MT↔LXX alignment for essentially every verse.
- **Mean 2.93 ATU lines per verse** across the corpus matches the Tanakh deployed grain
  (mechanical-first ATU breaks typical for clause-atom-level partitioning).
- **Pipeline mechanics are identical** to the Gen+Ruth proof-of-concept. The validation
  report on UD-PTNK gold (Gen+Ruth) reports per-gold-atom Jaccard ≈ 0.70 and cardinality
  match ≈ 40%. There is no reason to expect different mechanical behavior on other Hebrew
  books — the limiting factors are MT/LXX divergence (below), not algorithm.

## Where this substrate is weak

### Psalms — 68.9% CATSS coverage

The MT and LXX use **different Psalm numbering** (LXX combines MT 9+10, splits MT 116 and
147; total 150 in both but offsets vary across the book). The CATSS .par file is indexed
by **MT psalm numbers**, but CenterBLC indexes by **LXX psalm numbers**. We did not apply
a numbering-mapping table here. Verses where the LXX-side number maps to a different
MT-side number fall through to neighbor-inheritance / single-ATU fallback.

**To fix**: add a deterministic MT↔LXX Psalm mapping table (Brenton, Pietersma) and apply
it before lookup. Filed under deferred infrastructure for substrate v2.

### Jeremiah — 86.3% CATSS coverage

LXX Jeremiah is ~1/8 shorter and the **Oracles Against the Nations** appear in a different
position (LXX chs 25-31 ≈ MT chs 46-51; LXX chs 32-51 ≈ MT chs 25-45). The CATSS file uses
MT chapter numbers; CenterBLC uses LXX chapter numbers; lookups misalign in the displaced
range. The aligned 86.3% covers the consecutive front portion plus the matching rear.

**To fix**: chapter-mapping table for Jer (Tov 1981; standard reference).

### Daniel — 83.5% CATSS coverage

The 67 verses without CATSS alignment correspond to the **Greek additions** (Susanna,
Bel-and-the-Dragon, Prayer of Azariah / Song of the Three) — they are LXX-only material
with no MT counterpart. These default to single-ATU per verse. CATSS-Daniel (Old Greek)
covers only the verses with an MT correspondent.

This is **expected behavior** — the additions need a different projection path (in-Greek
syntax) which is the v2/UD-Greek route. Document as: "Greek additions render as single
ATUs in v1; v2 will use UD-Greek for these passages."

### Proverbs — 84.5% CATSS coverage

LXX Proverbs differs from MT both in **chapter reordering** (LXX appends MT 30:1-14 to
the end of LXX ch 24, then continues with MT 24:23-34, then MT 25-29 as LXX 30-34, then
MT 30:15ff + MT 31 as LXX 35-36) and in **content additions** (LXX has ~130 extra verses
of expansion material across chs 1-9 and 9-31). The 15.5% gap is the additions plus the
worst-case section of the reorder.

**To fix**: Proverbs MT↔LXX chapter+verse mapping (Cook 1997; Aitken).

### Sporadic single-verse misses (Deut 4:25, 28:64, Josh 22:34, 1Kgs 21:30-36, etc.)

These are individual verses where CATSS uses an MT-side reference (e.g. 1Kgs 21 = LXX
3Kgdms 21) but CenterBLC's LXX numbering for those particular verses diverges. The 1,189
total such verses across the corpus default to single-ATU rendering; they are not data
loss but they are **un-partitioned** by Hebrew projection.

## What's NOT in this substrate

- **Deuterocanonical books** (Tobit, Judith, 1-4 Maccabees, Wisdom, Sirach, Baruch,
  Epistle of Jeremiah, Psalms of Solomon, Odes, 1 Esdras, Dan-Theodotion). These are not
  in MT so CATSS does not align them; they would require a different projection path
  (in-Greek UD parsing). **Excluded from this staging substrate per task spec.**
- **Psalm 151** (LXX-only). Excluded same reason.
- **Greek additions inside canonical books** (Esther additions A-F, Susanna, Bel-and-the-
  Dragon, Prayer of Azariah). Where CenterBLC includes them under the canonical book they
  render as single-ATU-per-verse fallbacks (see "Daniel" above).

## Bookkeeping divergences from MT/Protestant chapter structure

The output **preserves LXX chapter numbering** (CenterBLC native) rather than overlaying
Protestant numbers. Differences:

- **Joel**: 4 chapters in LXX/MT Hebrew (English versions split LXX 2 → English 2+3, so
  English has 3 chapters). Our `joel-04.txt` corresponds to English Joel 3.
- **Malachi**: 3 chapters in LXX/MT Hebrew (English splits Mal 3 → 3+4). Our
  `malachi-03.txt` corresponds to English Mal 3+4.
- **Ezra-Nehemiah**: CenterBLC bundles both as "2Esdr" chs 1-23. We split: 2Esdr 1-10 →
  `ezra/`, 2Esdr 11-23 → `nehemiah/` (renumbered 1-13).
- **Proverbs**: LXX numbering has gaps (LXX chs 1-24, 30-36) reflecting the reordering
  described above. We preserve the LXX numbers. No `proverbs-25.txt` through
  `proverbs-29.txt`; instead `proverbs-30.txt` through `proverbs-36.txt` (LXX positions).

## Update 2026-12-02 — marker fix and label (atu-method decision m85)

The five spot checks of the promotion gate below were run on 2026-12-02 (atu-method m70). Every word was right, but most breaks fell mid-phrase. Exodus 14, 2 Kings 5 and Jeremiah 38 read POOR, and Daniel 3:24–90 had defects. Full record: `atu-method/2-evidence/finding-lxx-projection-2026-12-02.md`.

One cause was a bug. `tokenize_catss_lxx` / `tokenize_catss_mt` counted CATSS markers (`^`, `^^^`, `[36]`, `[..]`, digits) as words in 29% of verses, and `project_verse` hands out Greek words by count, so the breaks after a marker fell one word early. Both tokenizers now keep only tokens that hold a letter: a betacode letter on the Greek side, a Michigan-Claremont consonant on the Hebrew side, so `)$` "fire" is kept. `_calibrate_tokenizers()` asserts both poles.

**Applied to 22 books only:** Exodus, Leviticus, Numbers, Deuteronomy, Joshua, Judges, 1–2 Samuel, 1–2 Kings, 1–2 Chronicles, Nehemiah, Esther, Job, Isaiah, Ezekiel, Hosea, Amos, Habakkuk, Zephaniah and Malachi. Those are the books whose share of lines ending on καί / δέ / ὅτι / an article / a preposition dropped by more than 0.2 points; across them it fell from 12.7% to 10.5% overall. Exodus 14 and 2 Kings 5 were re-read and are better, with no new over-merge. The gate passed: 0 words changed in 21,343 verses.

**Not applied, kept as deployed 2026-05-30:**
- Psalms and Jeremiah. The re-read was worse: new mid-phrase breaks, and in Psalm 50 new two-clause lines. MT↔LXX numbering divergence means no fix of the count can help them.
- Proverbs and Daniel, the other two divergent books.
- Ezra, Lamentations, Jonah and Micah, whose rate rose slightly.
- Ecclesiastes, Song of Songs, Joel, Obadiah, Nahum, Haggai and Zechariah, which were unchanged or within 0.2 points.

`projection_stats.json` still describes the 2026-05-30 run.

**Every projected book (all but Genesis and Ruth) now opens with a note** that its line breaks are a rough projection, not checked line by line (`build_books.py` `PROJECTION_NOTE`).

What remains: `project_verse` still assigns by count, not by matching words, and takes each CATSS line's clause from its first MT word. Even fixed, Genesis and Ruth run through the projection give 9.7% against 1.6% on their gold syntax. A form-matching simulation is m85's step (3).

## Honest assessment

This is a **v1 substrate** in the strong sense: it's a candidate ATU partition derived
mechanically from the best available sources, with **known limits** at the MT↔LXX numbering
fault-lines (Psalms, Jeremiah, Proverbs) and at the Greek-only material (Daniel additions).
~95% of verses get a real CATSS-driven projection. The remaining ~5% render as single ATU
per verse — visible degradation but not silent failure.

**Promotion gate**: Stan should spot-check a sampling of:
- A Pentateuch chapter (any) — primary case where projection should be solid
- A historical-book chapter (Sam/Kings) — denser narrative, longer verses
- A Psalm in the MT/LXX-aligned range vs one in the offset range — visible quality gap
- A late Jeremiah chapter (LXX 30+) where reorder kicks in — expect degradation
- Daniel 3:24-90 (Prayer of Azariah / Song of the Three) — should be unbroken single ATUs

Pre-promote infrastructure work (deferred): MT↔LXX numbering tables for Psalms + Jeremiah
+ Proverbs to lift those three books to ≥98% coverage like the rest of the corpus.

## Pipeline source

- `C:/tmp/lxx_projection/pipeline.py` — projection logic (Gen+Ruth validated)
- `C:/tmp/lxx_projection/pipeline_scale.py` — this run's driver (scales to 39 books)
- `projection_stats.json` — per-book + overall stats produced by this run
