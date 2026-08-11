"""
LXX Hebrew-projection ATU pipeline — SCALE to 39 OT books.

Reuses projection logic from pipeline.py (validated on Gen+Ruth). This script
applies it to every Hebrew-source OT book (39 Protestant canon books) and
writes per-chapter ATU partition files in the deployed-Tanakh format:

  2-evidence/projection-v1/NN-bookname/bookname-CC.txt

  1:1
  ATU line 1 text
  ATU line 2 text

  1:2
  ATU line 1 text
  ...

Substrates (already validated):
  - CenterBLC LXX Text-Fabric (Rahlfs-1935) — word stream + book/chap/verse coords
  - CATSS MT-LXX parallel (.par) — line-by-line MT<->LXX alignment
  - Macula-Hebrew lowfat XML — leaf <wg class="cl"> = MT clause atoms

No UD-PTNK here (it's only Gen+Ruth gold; scoring was for the validation report).
We're now writing substrate files, not scoring.

Hebrew-source 39 books only. Deuterocanonical books are skipped per task spec.
"""

import os
import re
import sys
import json
from collections import defaultdict, Counter
from xml.etree import ElementTree as ET

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Reuse the validated projection from pipeline.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pipeline import (
    load_lxx_word_stream,
    parse_catss,
    load_macula_clause_atoms,
    project_verse,
    VERSE_HEADER as _OLD_VERSE_HEADER,  # we override below
)

# Need a relaxed verse-header regex that allows '/' in book token (e.g. '1Sam/K', '1/3Kgs')
import pipeline as _pl
_pl.VERSE_HEADER = re.compile(r'^([A-Za-z0-9/]+)\s+(\d+):(\d+)\s*$')

# Also need to handle Obadiah ("Obad N") — single-chapter, no colon — by patching
# parse_catss to accept that. We do it via a wrapper.

SUBSTRATE_CATSS = 'C:/Users/bibleman/repos/readers-lxx/private/substrate/ccat-mirror/parallel/'

OUT_ROOT = 'C:/Users/bibleman/repos/readers-lxx/2-evidence/projection-v1'

# ---------------------------------------------------------------------------
# Book table — 39 Protestant OT books
# Columns: (out_dir_num, out_slug, centerblc_book, catss_file, catss_book_token,
#           macula_glob, chap_offset_for_centerblc, n_chaps)
#
# Special cases:
#   - Ezra/Neh: centerblc uses '2Esdr' for both (Ezra = chs 1-10, Neh = chs 11-23 →
#     remapped to Neh chs 1-13). We split via chap_range filter.
#   - 1/2 Kings: CATSS uses '1/3Kgs' (1Kings = 1Sam in LXX = 3Kgdms), '2/4Kgs' (2Kings = 4Kgdms).
#   - Obadiah: single-chapter, CATSS verse-header format "Obad N" not "Obad 1:N".
#   - JoshA/JudgesA: CATSS has both A and B recensions. We use B (Vaticanus) which
#     is what CenterBLC's Rahlfs follows.
#
# Format per row:
#   (num, slug, centerblc_book, [catss_file, catss_token], macula_glob,
#    chap_remap_function-or-None, single_chapter_book_flag)
# ---------------------------------------------------------------------------

BOOK_TABLE = [
    (1,  'genesis',      'Gen',   '01.Genesis.par',  'Gen',   '-Gen-', None, False),
    (2,  'exodus',       'Exod',  '02.Exodus.par',   'Exod',  '-Exo-', None, False),
    (3,  'leviticus',    'Lev',   '03.Lev.par',      'Lev',   '-Lev-', None, False),
    (4,  'numbers',      'Num',   '04.Num.par',      'Num',   '-Num-', None, False),
    (5,  'deuteronomy',  'Deut',  '05.Deut.par',     'Deut',  '-Deu-', None, False),
    (6,  'joshua',       'Josh',  '06.JoshB.par',    'JoshB', '-Jos-', None, False),
    (7,  'judges',       'Judg',  '08.JudgesB.par',  'JudgB', '-Jdg-', None, False),
    (8,  'ruth',         'Ruth',  '10.Ruth.par',     'Ruth',  '-Rut-', None, False),
    (9,  '1samuel',      '1Sam',  '11.1Sam.par',     '1Sam/K','-1Sa-', None, False),
    (10, '2samuel',      '2Sam',  '12.2Sam.par',     '2Sam/K','-2Sa-', None, False),
    (11, '1kings',       '1Kgs',  '13.1Kings.par',   '1/3Kgs','-1Ki-', None, False),
    (12, '2kings',       '2Kgs',  '14.2Kings.par',   '2/4Kgs','-2Ki-', None, False),
    (13, '1chronicles',  '1Chr',  '15.1Chron.par',   '1Chr',  '-1Ch-', None, False),
    (14, '2chronicles',  '2Chr',  '16.2Chron.par',   '2Chr',  '-2Ch-', None, False),
    (15, 'ezra',         '2Esdr', '18.Ezra.par',     'Ezr',   '-Ezr-', 'ezra', False),
    (16, 'nehemiah',     '2Esdr', '19.Neh.par',      'Neh',   '-Neh-', 'neh',  False),
    (17, 'esther',       'Esth',  '18.Esther.par',   'Esth',  '-Est-', None, False),
    (18, 'job',          'Job',   '26.Job.par',      'Job',   '-Job-', None, False),
    (19, 'psalms',       'Ps',    '20.Psalms.par',   'Ps',    '-Psa-', None, False),
    (20, 'proverbs',     'Prov',  '23.Prov.par',     'Prov',  '-Pro-', None, False),
    (21, 'ecclesiastes', 'Qoh',   '24.Qoh.par',      'Qoh',   '-Ecc-', None, False),
    (22, 'songofsongs',  'Cant',  '25.Cant.par',     'Song',  '-Sng-', None, False),
    (23, 'isaiah',       'Isa',   '40.Isaiah.par',   'Isa',   '-Isa-', None, False),
    (24, 'jeremiah',     'Jer',   '41.Jer.par',      'Jer',   '-Jer-', None, False),
    (25, 'lamentations', 'Lam',   '43.Lam.par',      'Lam',   '-Lam-', None, False),
    (26, 'ezekiel',      'Ezek',  '44.Ezekiel.par',  'Ezek',  '-Ezk-', None, False),
    # Daniel: use OG (Old Greek). DanielTh (Theodotion) is an alternate version; OG is what
    # CenterBLC's Rahlfs presents under 'Dan' (per its 12 chapters matching Rahlfs Dan-OG).
    (27, 'daniel',       'Dan',   '45.DanielOG.par', 'Dan',   '-Dan-', None, False),
    (28, 'hosea',        'Hos',   '28.Hosea.par',    'Hos',   '-HOS-', None, False),
    (29, 'joel',         'Joel',  '31.Joel.par',     'Joel',  '-Jol-', None, False),
    (30, 'amos',         'Amos',  '30.Amos.par',     'Amos',  '-Amo-', None, False),
    (31, 'obadiah',      'Obad',  '33.Obadiah.par',  'Obad',  '-Oba-', None, True),
    (32, 'jonah',        'Jonah', '32.Jonah.par',    'Jonah', '-Jon-', None, False),
    (33, 'micah',        'Mic',   '29.Micah.par',    'Mic',   '-Mic-', None, False),
    (34, 'nahum',        'Nah',   '34.Nahum.par',    'Nah',   '-Nam-', None, False),
    (35, 'habakkuk',     'Hab',   '35.Hab.par',      'Hab',   '-Hab-', None, False),
    (36, 'zephaniah',    'Zeph',  '36.Zeph.par',     'Zeph',  '-Zep-', None, False),
    (37, 'haggai',       'Hag',   '37.Haggai.par',   'Hag',   '-Hag-', None, False),
    (38, 'zechariah',    'Zech',  '38.Zech.par',     'Zech',  '-Zec-', None, False),
    (39, 'malachi',      'Mal',   '39.Malachi.par',  'Mal',   '-Mal-', None, False),
]

# Canonical chapter counts (Protestant 39-book OT). Used as sanity checks.
CANONICAL_CHAP_COUNTS = {
    'genesis': 50, 'exodus': 40, 'leviticus': 27, 'numbers': 36, 'deuteronomy': 34,
    'joshua': 24, 'judges': 21, 'ruth': 4, '1samuel': 31, '2samuel': 24,
    '1kings': 22, '2kings': 25, '1chronicles': 29, '2chronicles': 36,
    'ezra': 10, 'nehemiah': 13, 'esther': 10, 'job': 42, 'psalms': 150,
    'proverbs': 31, 'ecclesiastes': 12, 'songofsongs': 8, 'isaiah': 66,
    'jeremiah': 52, 'lamentations': 5, 'ezekiel': 48, 'daniel': 12,
    'hosea': 14, 'joel': 3, 'amos': 9, 'obadiah': 1, 'jonah': 4, 'micah': 7,
    'nahum': 3, 'habakkuk': 3, 'zephaniah': 3, 'haggai': 2, 'zechariah': 14,
    'malachi': 4,
}
assert sum(CANONICAL_CHAP_COUNTS.values()) == 929, sum(CANONICAL_CHAP_COUNTS.values())

# ---------------------------------------------------------------------------
# CATSS parser — extended to handle:
#   - relaxed book token (slashes allowed)
#   - single-chapter books ("Obad N" with no colon → treat as 1:N)
# ---------------------------------------------------------------------------

VERSE_HEADER_FULL = re.compile(r'^([A-Za-z0-9/]+)\s+(\d+):(\d+)\s*$')
VERSE_HEADER_SINGLE = re.compile(r'^([A-Za-z0-9/]+)\s+(\d+)\s*$')


def parse_catss_v2(book_filename, target_token, single_chapter=False):
    """Parse CATSS .par file, returning dict (book, chap, verse) -> list of alignment lines.

    Args:
      book_filename: e.g. '01.Genesis.par'
      target_token: book token to keep (e.g. 'Gen', '1Sam/K', '1/3Kgs', 'Obad').
      single_chapter: if True, parser accepts "TOKEN N" headers and maps to (TOKEN, 1, N).

    Each alignment line entry has keys mt_raw, lxx_raw, mt_tokens, lxx_tokens, idx.
    """
    path = os.path.join(SUBSTRATE_CATSS, book_filename)
    if not os.path.exists(path):
        return {}
    out = {}
    cur = None
    with open(path, encoding='cp1252', errors='replace') as f:
        for raw in f:
            line = raw.rstrip('\n').rstrip('\r')
            stripped = line.strip()
            if not stripped:
                cur = None
                continue
            # try full chap:verse header
            m = VERSE_HEADER_FULL.match(stripped)
            if m:
                bk = m.group(1)
                if bk == target_token:
                    cur = (bk, int(m.group(2)), int(m.group(3)))
                    out[cur] = []
                else:
                    cur = None
                continue
            if single_chapter:
                m2 = VERSE_HEADER_SINGLE.match(stripped)
                if m2:
                    bk = m2.group(1)
                    if bk == target_token:
                        cur = (bk, 1, int(m2.group(2)))
                        out[cur] = []
                    else:
                        cur = None
                    continue
            if cur is None:
                continue
            parts = line.split('\t')
            if len(parts) < 2:
                parts = re.split(r' {2,}|\t', line)
                if len(parts) < 2:
                    parts.append('')
            mt_raw = parts[0].strip()
            lxx_raw = parts[1].strip() if len(parts) > 1 else ''
            from pipeline import tokenize_catss_mt, tokenize_catss_lxx
            mt_tokens = tokenize_catss_mt(mt_raw)
            lxx_tokens = tokenize_catss_lxx(lxx_raw)
            out[cur].append({
                'mt_raw': mt_raw, 'lxx_raw': lxx_raw,
                'mt_tokens': mt_tokens, 'lxx_tokens': lxx_tokens,
                'idx': len(out[cur]),
            })
    return out


# ---------------------------------------------------------------------------
# Macula loader override — we need it to accept the FULL set of macula book codes
# (the upstream pipeline's load_macula_clause_atoms hardcoded just Gen/Exo/Lev/etc).
# Simplest: monkey-patch the bk-mapping branch via a wrapper.
# ---------------------------------------------------------------------------

MACULA_BK_TO_CENTERBLC = {
    'GEN': 'Gen', 'EXO': 'Exod', 'LEV': 'Lev', 'NUM': 'Num', 'DEU': 'Deut',
    'JOS': 'Josh', 'JDG': 'Judg', 'RUT': 'Ruth',
    '1SA': '1Sam', '2SA': '2Sam', '1KI': '1Kgs', '2KI': '2Kgs',
    '1CH': '1Chr', '2CH': '2Chr',
    # Ezra+Neh both live under CenterBLC's '2Esdr' (Ezra=chs 1-10, Neh=chs 11-23,
    # remapped at the caller). We use 'Ezr'/'Neh' here as the *macula side* canonical
    # token; the wrapper just keys by whatever target_token is requested.
    'EZR': '2Esdr', 'NEH': '2Esdr',
    'EST': 'Esth', 'JOB': 'Job', 'PSA': 'Ps', 'PRO': 'Prov', 'ECC': 'Qoh',
    # Song of Songs: CenterBLC = 'Cant'
    'SNG': 'Cant', 'ISA': 'Isa', 'JER': 'Jer', 'LAM': 'Lam', 'EZK': 'Ezek',
    'DAN': 'Dan',
    'HOS': 'Hos', 'JOL': 'Joel', 'AMO': 'Amos', 'OBA': 'Obad', 'JON': 'Jonah',
    'MIC': 'Mic', 'NAM': 'Nah', 'HAB': 'Hab', 'ZEP': 'Zeph', 'HAG': 'Hag',
    'ZEC': 'Zech', 'MAL': 'Mal',
}


def load_macula_v2(macula_glob, macula_bk_code):
    """Wrapper that returns macula clause-atoms keyed by (centerblc_book, chap, verse).

    Uses the upstream load_macula_clause_atoms but remaps the book key after.
    `macula_bk_code` is the *Macula* code (e.g. 'GEN', '1SA'). `macula_glob` is the
    filename substring (e.g. '-Gen-', '-1Sa-') used to filter files.
    """
    raw = load_macula_clause_atoms(macula_glob)
    # raw is keyed by (book_capitalized, chap, verse) per the existing code's
    # capitalize() logic. Re-key by (centerblc_token, chap, verse).
    target_token = MACULA_BK_TO_CENTERBLC[macula_bk_code]
    out = {}
    for (bk, ch, vs), info in raw.items():
        # The existing code maps GEN -> 'Gen', RUT -> 'Ruth', etc., but it doesn't
        # cover all our books. Trust the file-glob filter: any verse from this glob
        # belongs to our target book.
        out[(target_token, ch, vs)] = info
    return out


# ---------------------------------------------------------------------------
# Output rendering
# ---------------------------------------------------------------------------

def render_verse(lxx_words, projected):
    """Given LXX words [{text, pos, gid}, ...] and projected atom indices (parallel list),
    return list of ATU lines (each = string of space-joined words).
    """
    if not lxx_words:
        return []
    n = min(len(lxx_words), len(projected))
    lines = []
    cur_atom = None
    cur_words = []
    for i in range(n):
        atom = projected[i]
        if atom != cur_atom:
            if cur_words:
                lines.append(' '.join(cur_words))
            cur_atom = atom
            cur_words = [lxx_words[i]['text']]
        else:
            cur_words.append(lxx_words[i]['text'])
    if cur_words:
        lines.append(' '.join(cur_words))
    # If any LXX words exceeded projected length, dump them on the last line
    if len(lxx_words) > n:
        tail = ' '.join(w['text'] for w in lxx_words[n:])
        if lines:
            lines[-1] = lines[-1] + ' ' + tail
        else:
            lines.append(tail)
    return lines


def write_book(out_root, num, slug, chapters_dict, stats_collector):
    """chapters_dict: {chap: {verse: [atu_line, ...]}}"""
    book_dir = os.path.join(out_root, f'{num:02d}-{slug}')
    os.makedirs(book_dir, exist_ok=True)
    files_written = 0
    verses_written = 0
    atus_written = 0
    for chap in sorted(chapters_dict.keys()):
        verses = chapters_dict[chap]
        if not verses:
            continue
        path = os.path.join(book_dir, f'{slug}-{chap:02d}.txt')
        with open(path, 'w', encoding='utf-8') as f:
            for vs in sorted(verses.keys()):
                lines = verses[vs]
                if not lines:
                    continue
                f.write(f'{chap}:{vs}\n')
                for L in lines:
                    f.write(L + '\n')
                f.write('\n')
                verses_written += 1
                atus_written += len(lines)
        files_written += 1
    stats_collector['files_written'] += files_written
    stats_collector['verses_written'] += verses_written
    stats_collector['atus_written'] += atus_written
    return files_written, verses_written, atus_written


# ---------------------------------------------------------------------------
# Main scaling pass
# ---------------------------------------------------------------------------

def main():
    os.makedirs(OUT_ROOT, exist_ok=True)
    print(f'Output root: {OUT_ROOT}', flush=True)

    print('\n[1/4] Loading CenterBLC LXX word stream (all books)...', flush=True)
    lxx_stream = load_lxx_word_stream()
    print(f'  loaded {sum(len(v) for v in lxx_stream.values()):,} LXX words '
          f'across {len(lxx_stream):,} verses', flush=True)

    # Per-book stats accumulator
    overall_stats = {'files_written': 0, 'verses_written': 0, 'atus_written': 0}
    per_book_stats = {}
    no_catss_alignment_verses = []  # verses with empty CATSS entry
    low_coverage_books = []          # books with <80% CATSS coverage of LXX verses

    print('\n[2/4] Processing each book...\n', flush=True)
    for row in BOOK_TABLE:
        num, slug, cb_book, catss_file, catss_token, macula_glob, chap_remap, is_single = row
        print(f'  [{num:02d}] {slug} (CenterBLC={cb_book}, CATSS={catss_file}:{catss_token}, '
              f'Macula={macula_glob})', flush=True)

        # CenterBLC verses for this book.
        # Drop singleton-chapter "sentinels" (end-of-book metadata anomalies in CenterBLC's TF
        # that appear as a chapter with exactly 1 verse, e.g. Ruth ch 8, Mal ch 45, Prov ch 27).
        n_canon_chaps = CANONICAL_CHAP_COUNTS[slug]
        # Per-chapter verse counts for this book in raw CenterBLC space
        chap_vcount = Counter()
        for (b, ch, vs) in lxx_stream.keys():
            if b == cb_book:
                chap_vcount[ch] += 1
        # singleton chapters (likely sentinels): drop unless they're a canonical single-chapter book
        singleton_chaps = {ch for ch, n in chap_vcount.items() if n == 1}
        if slug == 'ezra':
            cb_verses = {k: v for k, v in lxx_stream.items()
                         if k[0] == cb_book and 1 <= k[1] <= 10 and k[1] not in singleton_chaps}
            cb_verses_remapped = {(cb_book, ch, vs): v for (b, ch, vs), v in cb_verses.items()}
        elif slug == 'nehemiah':
            cb_verses = {k: v for k, v in lxx_stream.items()
                         if k[0] == cb_book and 11 <= k[1] <= 23 and k[1] not in singleton_chaps}
            cb_verses_remapped = {(cb_book, ch - 10, vs): v for (b, ch, vs), v in cb_verses.items()}
        else:
            # Take ALL non-singleton chapters in CenterBLC for this book. LXX numbering may
            # differ from Protestant (e.g. LXX Prov has chs 1-24, 30-36 = 31 real chapters
            # but renumbered; Mal has 3 chs; Psalms has 151). We preserve the LXX numbering.
            cb_verses = {k: v for k, v in lxx_stream.items()
                         if k[0] == cb_book and k[1] not in singleton_chaps
                         and k[1] >= 1}
            # Drop Ps 151 explicitly (it's LXX-only material outside Protestant canon)
            if slug == 'psalms':
                cb_verses = {k: v for k, v in cb_verses.items() if k[1] <= 150}
            cb_verses_remapped = cb_verses
        n_lxx_verses = len(cb_verses_remapped)

        # CATSS
        catss = parse_catss_v2(catss_file, catss_token, single_chapter=is_single)
        # CATSS keys use catss_token as book; we use (cb_book, ch, vs) externally
        catss_by_canon = {}
        for (bk, ch, vs), lines in catss.items():
            if slug == 'nehemiah':
                # CATSS Neh chs 1-13 already canonical
                catss_by_canon[(cb_book, ch, vs)] = lines
            else:
                catss_by_canon[(cb_book, ch, vs)] = lines

        # Macula
        try:
            macula_bk_code = {
                'genesis': 'GEN', 'exodus': 'EXO', 'leviticus': 'LEV', 'numbers': 'NUM',
                'deuteronomy': 'DEU', 'joshua': 'JOS', 'judges': 'JDG', 'ruth': 'RUT',
                '1samuel': '1SA', '2samuel': '2SA', '1kings': '1KI', '2kings': '2KI',
                '1chronicles': '1CH', '2chronicles': '2CH', 'ezra': 'EZR', 'nehemiah': 'NEH',
                'esther': 'EST', 'job': 'JOB', 'psalms': 'PSA', 'proverbs': 'PRO',
                'ecclesiastes': 'ECC', 'songofsongs': 'SNG', 'isaiah': 'ISA',
                'jeremiah': 'JER', 'lamentations': 'LAM', 'ezekiel': 'EZK', 'daniel': 'DAN',
                'hosea': 'HOS', 'joel': 'JOL', 'amos': 'AMO', 'obadiah': 'OBA',
                'jonah': 'JON', 'micah': 'MIC', 'nahum': 'NAM', 'habakkuk': 'HAB',
                'zephaniah': 'ZEP', 'haggai': 'HAG', 'zechariah': 'ZEC', 'malachi': 'MAL',
            }[slug]
            macula = load_macula_v2(macula_glob, macula_bk_code)
        except Exception as e:
            print(f'    Macula load FAILED: {e}', flush=True)
            macula = {}

        # Project each LXX verse → ATU lines
        chapters_dict = defaultdict(dict)
        n_catss_aligned = 0
        n_no_catss = 0
        n_no_macula = 0
        n_no_alignment = 0  # verses where projection produced nothing useful

        for ref_canon, words in cb_verses_remapped.items():
            b, ch, vs = ref_canon
            # Map to CATSS key (which is (catss_token, ch, vs) but here we used (cb_book, ch, vs))
            catss_lines = catss_by_canon.get((cb_book, ch, vs))
            macula_info = macula.get((cb_book, ch, vs))

            if catss_lines is None or not catss_lines:
                # No CATSS for this verse — entire verse as 1 ATU (LXX-only / unaligned)
                n_no_catss += 1
                no_catss_alignment_verses.append(f'{slug} {ch}:{vs}')
                lines_text = [' '.join(w['text'] for w in words)]
            elif macula_info is None or not macula_info.get('word_to_atom'):
                # CATSS present but no Macula → all in 1 atom
                n_no_macula += 1
                lines_text = [' '.join(w['text'] for w in words)]
            else:
                n_catss_aligned += 1
                projected = project_verse(catss_lines, macula_info, words)
                lines_text = render_verse(words, projected)
                if not lines_text:
                    n_no_alignment += 1
                    lines_text = [' '.join(w['text'] for w in words)]

            chapters_dict[ch][vs] = lines_text

        # Write
        files_w, verses_w, atus_w = write_book(OUT_ROOT, num, slug, chapters_dict, overall_stats)
        catss_coverage_pct = (n_catss_aligned / n_lxx_verses * 100) if n_lxx_verses else 0.0
        per_book_stats[slug] = {
            'num': num,
            'centerblc_book': cb_book,
            'catss_file': catss_file,
            'catss_token': catss_token,
            'macula_glob': macula_glob,
            'n_lxx_verses': n_lxx_verses,
            'n_catss_aligned': n_catss_aligned,
            'n_no_catss': n_no_catss,
            'n_no_macula': n_no_macula,
            'catss_coverage_pct': round(catss_coverage_pct, 1),
            'files_written': files_w,
            'verses_written': verses_w,
            'atus_written': atus_w,
            'mean_atus_per_verse': round(atus_w / verses_w, 2) if verses_w else 0.0,
            'expected_chapters': n_canon_chaps,
            'observed_chapters': len(chapters_dict),
        }
        if catss_coverage_pct < 80.0:
            low_coverage_books.append((slug, catss_coverage_pct))
        print(f'    LXX verses: {n_lxx_verses}, CATSS-aligned: {n_catss_aligned} '
              f'({catss_coverage_pct:.1f}%), files: {files_w}, atus: {atus_w}', flush=True)

    print('\n[3/4] Writing stats artifacts...', flush=True)

    # Save per-book stats JSON
    stats_path = os.path.join(OUT_ROOT, 'projection_stats.json')
    with open(stats_path, 'w', encoding='utf-8') as f:
        json.dump({
            'overall': overall_stats,
            'per_book': per_book_stats,
            'low_coverage_books': low_coverage_books,
            'n_verses_no_catss_alignment': len(no_catss_alignment_verses),
            'sample_verses_no_catss': no_catss_alignment_verses[:50],
        }, f, ensure_ascii=False, indent=2)
    print(f'  wrote {stats_path}', flush=True)

    print('\n[4/4] Done.\n')
    print('=== OVERALL ===')
    print(f'Files written: {overall_stats["files_written"]:,}')
    print(f'Verses written: {overall_stats["verses_written"]:,}')
    print(f'ATU lines written: {overall_stats["atus_written"]:,}')
    print(f'Mean ATUs/verse: {overall_stats["atus_written"]/max(1,overall_stats["verses_written"]):.2f}')
    print(f'Low CATSS-coverage books (<80%): {low_coverage_books}')

    return overall_stats, per_book_stats


if __name__ == '__main__':
    main()
