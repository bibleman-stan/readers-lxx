"""
LXX Hebrew-projection ATU pipeline.

Substrates:
  1. CATSS MT-LXX parallel alignment (.par files, Tov-Polak)
  2. Macula-Hebrew lowfat XML (gold clause-atoms via <wg class="cl"> nesting)
  3. CenterBLC LXX Text-Fabric (Rahlfs-1935 word stream, per-word book/chapter/verse)
  4. UD_Ancient_Greek-PTNK CoNLL-U (gold LXX syntax: Gen + Ruth only)

Plan:
  A. Build LXX word stream from CenterBLC. Per verse: list of word tokens (with index).
  B. Parse CATSS .par for Gen + Ruth: per verse, list of (mt_text, lxx_text) lines.
     Each line is one "alignment unit" of N MT words to M LXX words.
  C. Parse Macula-Hebrew lowfat for Gen + Ruth: per verse, assign each MT word to a clause-atom
     index within that verse (via <wg class="cl"> ancestor chain).
  D. Project: for each LXX word at (book, chap, verse, pos), find which CATSS line it belongs to;
     find which MT words are in that line; look up MT clause-atom; assign LXX word to a projected
     clause-atom line.
  E. Extract gold: parse UD-PTNK CoNLL-U. Each sentence # sent_id = Septuagint-Genesis-1:1-grc
     is an ATU line (UD sentence boundaries correspond to clause atoms).
  F. Align CenterBLC LXX words to UD-PTNK tokens within each verse and score:
     - cardinality match (#projected lines vs #gold lines per verse)
     - per-line Jaccard between projected partition and gold partition

Output: report.md (summary) + verse_scores.json (per-verse) + pipeline.py (this).
"""

import os
import re
import json
import sys
import unicodedata
from collections import defaultdict, Counter
from xml.etree import ElementTree as ET

# Force utf-8 on Windows
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

SUBSTRATE_LXX_TF = 'C:/Users/bibleman/repos/readers-lxx/private/substrate/centerblc-lxx/tf/1935/'
SUBSTRATE_CATSS = 'C:/Users/bibleman/repos/readers-lxx/private/substrate/ccat-mirror/parallel/'
SUBSTRATE_MACULA = 'C:/Users/bibleman/repos/biblical-corpora/macula-hebrew/WLC/lowfat/'
SUBSTRATE_UD = 'C:/Users/bibleman/repos/readers-lxx/private/substrate/ud-ptnk/'

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'research', 'projection-v1-validation')

# ---------------------------------------------------------------------------
# Step A: CenterBLC LXX word stream
# ---------------------------------------------------------------------------

def _read_tf_feature(name):
    path = os.path.join(SUBSTRATE_LXX_TF, name + '.tf')
    with open(path, encoding='utf-8') as f:
        lines = f.readlines()
    # skip metadata until first blank line
    for i, l in enumerate(lines):
        if l == '\n':
            return [x.rstrip('\n') for x in lines[i+1:]]
    return [x.rstrip('\n') for x in lines]


def load_lxx_word_stream():
    """Returns dict: (book, chap, verse) -> list of (word_text, position_in_verse, global_idx)"""
    books = _read_tf_feature('book')
    chaps = _read_tf_feature('chapter')
    verses = _read_tf_feature('verse')
    words = _read_tf_feature('word')
    # otype.tf says words are nodes 1..623693
    assert len(books) >= 623693, f'unexpected book count {len(books)}'
    assert len(chaps) >= 623693, f'unexpected chap count {len(chaps)}'
    assert len(verses) >= 623693, f'unexpected verse count {len(verses)}'
    assert len(words) >= 623693, f'unexpected word count {len(words)}'

    stream = defaultdict(list)
    for i in range(623693):
        b = books[i]
        try:
            c = int(chaps[i])
            v = int(verses[i])
        except ValueError:
            continue
        w = words[i]
        if not w:
            continue
        ref = (b, c, v)
        pos = len(stream[ref]) + 1
        stream[ref].append({'text': w, 'pos': pos, 'gid': i+1})
    return stream


# ---------------------------------------------------------------------------
# Step B: CATSS parallel parser
# ---------------------------------------------------------------------------

# CATSS book name -> our canonical CenterBLC book name
CATSS_BOOK_MAP = {
    'Gen': 'Gen',
    'Exod': 'Exod', 'Exo': 'Exod',
    'Lev': 'Lev', 'Levi': 'Lev',
    'Num': 'Num',
    'Deut': 'Deut',
    'Ruth': 'Ruth',
}

VERSE_HEADER = re.compile(r'^([A-Za-z0-9]+)\s+(\d+):(\d+)\s*$')

# CATSS Hebrew transliteration alphabet (Michigan-Claremont)
# We don't need to convert it back to Hebrew — we just need word counts and surface tokens.
# Special markers:
#   --- = MT element missing in LXX (or vice versa)
#   --+ = element added (plus) — Hebrew column has --+ when LXX adds
#   =:  = retroversion (col b)
#   {...} = equiv reflected elsewhere
#   ~  = transposition marker
#   .lb, .a etc. = annotations
#   Multiple MT words joined by maqqef (-) or space


def parse_catss(book_filename):
    """
    Parse a single CATSS .par file. Returns:
      dict: (book, chap, verse) -> list of alignment lines.
        Each alignment line: {'mt': str (raw left), 'lxx': str (raw right), 'mt_tokens': [...], 'lxx_tokens': [...], 'idx': int}
    """
    path = os.path.join(SUBSTRATE_CATSS, book_filename)
    if not os.path.exists(path):
        return {}
    out = {}
    cur = None
    cur_book = None
    with open(path, encoding='cp1252', errors='replace') as f:
        for raw in f:
            line = raw.rstrip('\n').rstrip('\r')
            stripped = line.strip()
            if not stripped:
                cur = None
                continue
            m = VERSE_HEADER.match(stripped)
            if m:
                bk_raw, ch, vs = m.group(1), int(m.group(2)), int(m.group(3))
                bk = CATSS_BOOK_MAP.get(bk_raw, bk_raw)
                cur_book = bk
                cur = (bk, ch, vs)
                out[cur] = []
                continue
            if cur is None:
                continue
            # Split on tab(s)
            parts = line.split('\t')
            # Pad to 2
            if len(parts) < 2:
                # Sometimes header continues; try multiple spaces
                parts = re.split(r' {2,}|\t', line)
                if len(parts) < 2:
                    parts.append('')
            mt_raw = parts[0].strip()
            lxx_raw = parts[1].strip() if len(parts) > 1 else ''

            # Tokenize MT side: count "real" Hebrew words (not --- or markers)
            mt_tokens = tokenize_catss_mt(mt_raw)
            lxx_tokens = tokenize_catss_lxx(lxx_raw)

            out[cur].append({
                'mt_raw': mt_raw,
                'lxx_raw': lxx_raw,
                'mt_tokens': mt_tokens,
                'lxx_tokens': lxx_tokens,
                'idx': len(out[cur]),
            })
    return out


def tokenize_catss_mt(s):
    """Return list of MT word-strings (Michigan-Claremont transliteration), excluding markers.

    The MT field can contain things like:
      'W/H/)RC'                  -> 1 word, prefix-conjoined  -> ['W/H/)RC'] (1 word)
      ')T H/$MYM'                -> 2 words: ')T', 'H/$MYM'   (note: prep before word usually own token)
      'B/YMY =B/'                -> 1 word ['B/YMY'] (=B/ is retroversion in col b for that single word)
      '--+'                      -> 0 words (LXX plus, no MT)
      '---'                      -> 0 words
      '{...}'                    -> 0 words (equivalent elsewhere)
      '--+ =;W/YHY <1.7>'        -> 0 words (LXX plus with retroverted MT in col b — not in MT)
    """
    if not s:
        return []
    # Strip retroversion col-b (anything after =, including =:, =;, =%, etc.)
    s = re.sub(r'\s*=[^\s].*$', '', s)
    # Strip {...} {...d} {...p} {...r} markers and other braces
    s = re.sub(r'\{[^}]*\}', '', s)
    # Strip notation marks like .lb, .a, .s, .j, .w, .rd, .m, .z
    s = re.sub(r'\.\w+\b', '', s)
    # Strip plus/minus and bracket markers
    s = s.replace('--+', '').replace('---', '').replace('~', '').replace("''", '')
    # Strip <verse> refs like <1.7>
    s = re.sub(r'<[^>]+>', '', s)
    # Strip leading/trailing whitespace and split on whitespace
    s = s.strip()
    if not s:
        return []
    # Token = run of Hebrew transliteration chars
    # Michigan-Claremont uses )(*BGDHWZX+YKLMNS#&CPQR$T,/-:.0123456789AFIOEUW".'
    # But for counting we just split on whitespace.
    toks = [t for t in s.split() if t and not all(c in '?*[]()' for c in t)]
    # A token is a word only if it holds a Michigan-Claremont consonant; CATSS markers
    # (^, ^^^, [..], digits, >) are not words and must not take an MT position (m85, 2026-12-02).
    return [t for t in toks if MC_CONSONANT.search(t)]


# Michigan-Claremont consonants: ) B G D H W Z X + Y K L M N S ( P C Q R & $ T, plus # as listed above.
MC_CONSONANT = re.compile(r"[)(BGDHWZX+YKLMNSPCQR&$#T]")
# CCAT betacode Greek letters are A-Z; a token with none is a marker (^, [36] ...), not a word.
BETACODE_LETTER = re.compile(r"[A-Za-z]")


def tokenize_catss_lxx(s):
    """Return list of LXX word-strings (CCAT betacode), excluding markers."""
    if not s:
        return []
    s = re.sub(r'\{[^}]*\}', '', s)
    s = re.sub(r'\.\w+\b', '', s)
    s = s.replace('--+', '').replace('---', '').replace('~', '').replace("''", '')
    s = re.sub(r'<[^>]+>', '', s)
    s = s.strip()
    if not s:
        return []
    toks = [t for t in s.split() if t and not all(c in '?*[]()' for c in t)]
    # Markers with no Greek letter were counted as words, so every later CATSS line got its
    # Greek one word early (Exod 14:15 'EI)=PEN ^ DE\\'; 29% of CATSS verses) (m85, 2026-12-02).
    return [t for t in toks if BETACODE_LETTER.search(t)]


def _calibrate_tokenizers():
    """Both poles: markers dropped, real words kept (incl. letterless-looking MT )$ 'fire')."""
    assert tokenize_catss_lxx("EI)=PEN ^ DE\\") == ["EI)=PEN", "DE\\"]
    assert tokenize_catss_lxx("KU/RIOS [36]") == ["KU/RIOS"]
    assert tokenize_catss_mt(")$ [..] 1 ^^^ W/Y)MR") == [")$", "W/Y)MR"]
    assert tokenize_catss_mt(")L") == [")L"]


_calibrate_tokenizers()


# ---------------------------------------------------------------------------
# Step C: Macula-Hebrew clause-atom assignment
# ---------------------------------------------------------------------------

def load_macula_clause_atoms(book_filename_glob):
    """
    For each (book, chap, verse, mt_word_pos) -> clause_atom_index_within_verse.
    Clause atom = each top-level <wg class="cl"> within a <sentence>. We number them per-verse
    in document order based on the first <w> child's verse reference.

    Returns dict: (book, chap, verse) -> {mt_word_pos: clause_atom_idx} plus 'count': N
    Also returns: (book, chap, verse) -> list of MT word texts in document order
    """
    files = sorted([f for f in os.listdir(SUBSTRATE_MACULA) if book_filename_glob in f])
    result = {}    # (b,c,v) -> dict: word_pos -> ca_idx
    word_streams = {}  # (b,c,v) -> list of word texts in order

    for fname in files:
        path = os.path.join(SUBSTRATE_MACULA, fname)
        try:
            tree = ET.parse(path)
        except ET.ParseError as e:
            print(f'  XML parse error in {fname}: {e}', file=sys.stderr)
            continue
        root = tree.getroot()
        # Each <sentence> contains a <p> followed by clause <wg class="cl"> elements
        for sentence in root.iter('sentence'):
            sid = sentence.get('id')  # e.g. "GEN 1:1"
            if not sid:
                continue
            m = re.match(r'(\w+)\s+(\d+):(\d+)', sid)
            if not m:
                continue
            bk_raw, chap, verse = m.group(1), int(m.group(2)), int(m.group(3))
            # Map "GEN" -> "Gen", etc.
            bk = bk_raw.capitalize()
            if bk == 'Gen': bk = 'Gen'
            elif bk == 'Exo': bk = 'Exod'  # macula uses GEN, EXO, LEV...
            elif bk == 'Lev': bk = 'Lev'
            elif bk == 'Num': bk = 'Num'
            elif bk == 'Deu': bk = 'Deut'
            elif bk == 'Rut': bk = 'Ruth'
            else: bk = bk_raw.capitalize()

            key = (bk, chap, verse)
            if key not in result:
                result[key] = {}
                word_streams[key] = []

            # Find clause-atoms: any <wg class="cl"> that is "atomic" (its rule is not a
            # clause-coordination wrapper). Coordination wrappers (e.g. rule="Conj4CL",
            # rule="CLaCL") group multiple clause-atoms together; we descend through them
            # to reach the leaf clauses.
            ca_idx = [0]

            COORD_RULES = {'Conj2CL', 'Conj3CL', 'Conj4CL', 'Conj5CL', 'Conj6CL',
                           'Conj7CL', 'Conj8CL', 'Conj9CL', 'CLaCL', 'CLandCL'}

            def is_cl_wg(elt):
                if elt.tag != 'wg':
                    return False
                cls = (elt.get('class') or '').split()
                return 'cl' in cls

            def is_coord_wrapper(elt):
                if not is_cl_wg(elt):
                    return False
                rule = elt.get('rule') or ''
                return rule in COORD_RULES

            def has_nested_cl(elt):
                # True if this wg contains nested cl wgs (i.e. it's a wrapper of atoms)
                for c in elt.iter('wg'):
                    if c is elt:
                        continue
                    if is_cl_wg(c):
                        return True
                return False

            def emit_clause_atom(elt):
                ca_idx[0] += 1
                this_ca = ca_idx[0]
                for w in elt.iter('w'):
                    ref = w.get('ref')
                    if ref:
                        mref = re.match(r'(\w+)\s+(\d+):(\d+)!(\d+)', ref)
                        if mref:
                            wpos = int(mref.group(4))
                            if mref.group(2) == str(chap) and mref.group(3) == str(verse):
                                while len(word_streams[key]) < wpos:
                                    word_streams[key].append(None)
                                word_streams[key][wpos-1] = w.text or ''
                                if wpos not in result[key]:
                                    result[key][wpos] = this_ca

            def walk(elt, inside_cl):
                if is_cl_wg(elt) and not inside_cl:
                    # Heuristic: a wg.class=cl is a "clause-atom" iff it has NO nested cl wgs.
                    # If it contains nested cl wgs, it's a wrapper / coordination — descend.
                    nested_cl = False
                    for c in elt.iter('wg'):
                        if c is elt:
                            continue
                        if is_cl_wg(c):
                            nested_cl = True
                            break
                    if nested_cl:
                        for c in elt:
                            walk(c, False)
                        return
                    # Leaf clause-atom
                    emit_clause_atom(elt)
                    return
                for c in elt:
                    walk(c, inside_cl)

            for child in sentence:
                walk(child, False)

            # Handle MT words NOT inside any clause-atom (e.g. conjunctions, sentence-level punct/words)
            # Attach them to the nearest preceding clause-atom by word position
            # First pass: collect all word positions in this sentence's verse
            sentence_words = []
            for w in sentence.iter('w'):
                ref = w.get('ref')
                if ref:
                    mref = re.match(r'(\w+)\s+(\d+):(\d+)!(\d+)', ref)
                    if mref and mref.group(2) == str(chap) and mref.group(3) == str(verse):
                        wpos = int(mref.group(4))
                        sentence_words.append((wpos, w.text or ''))
                        # Add to streams
                        while len(word_streams[key]) < wpos:
                            word_streams[key].append(None)
                        if word_streams[key][wpos-1] is None:
                            word_streams[key][wpos-1] = w.text or ''
            # For each word not yet assigned, attach to previous CA (or next if first)
            sentence_words.sort()
            for wpos, _ in sentence_words:
                if wpos not in result[key]:
                    # find previous assigned
                    prev_ca = None
                    for p in range(wpos-1, 0, -1):
                        if p in result[key]:
                            prev_ca = result[key][p]
                            break
                    if prev_ca is None:
                        # find next
                        for p in range(wpos+1, max((sw[0] for sw in sentence_words))+1):
                            if p in result[key]:
                                prev_ca = result[key][p]
                                break
                    if prev_ca is None:
                        prev_ca = 1  # fallback
                    result[key][wpos] = prev_ca
    # Convert dict to ordered atoms-per-verse
    summary = {}
    for key, wp_to_ca in result.items():
        if not wp_to_ca: continue
        n_atoms = max(wp_to_ca.values())
        summary[key] = {
            'word_to_atom': dict(wp_to_ca),
            'n_atoms': n_atoms,
            'word_texts': word_streams[key],
        }
    return summary


# ---------------------------------------------------------------------------
# Step E: UD-PTNK gold partition extraction
# ---------------------------------------------------------------------------

def load_ud_gold():
    """Returns dict: (book, chap, verse) -> list of clause-atoms, each = list of word tokens
    (excluding PUNCT).

    UD-PTNK has one *sentence* per verse, but the dependency tree exposes the clause structure.
    We derive clause-atoms by partitioning each sentence at:
      - the root
      - every `parataxis` child of any node
      - every `conj` child of the root or another conj IF the subtree contains a verbal head
        (VERB/AUX root, or contains a verbal predicate)
      - every `ccomp`/`advcl`/`acl` child of root IF its head is a verb and it has its own subject
        (more conservative: just include parataxis + finite-conj for now)

    Simpler conservative rule that matches Hebrew BHSA clause-atom granularity:
      atom-head = node such that:
        (a) it's the root, OR
        (b) it's a `conj` whose parent is the root (chain of equal predicates), OR
        (c) it's a `parataxis` of anything.
      Each atom = the subtree of its head, minus subtrees rooted at OTHER atom-heads
      (so atoms don't overlap).
    """
    out = defaultdict(list)
    for fname in ['grc_ptnk-ud-train.conllu', 'grc_ptnk-ud-dev.conllu', 'grc_ptnk-ud-test.conllu']:
        path = os.path.join(SUBSTRATE_UD, fname)
        if not os.path.exists(path):
            continue
        with open(path, encoding='utf-8') as f:
            cur_sid = None
            cur_tokens = []  # list of (tid, form, upos, head, deprel)
            for line in f:
                line = line.rstrip('\n')
                if line.startswith('# sent_id = '):
                    cur_sid = line[len('# sent_id = '):]
                    cur_tokens = []
                elif line.startswith('#'):
                    continue
                elif line == '':
                    if cur_sid and cur_tokens:
                        m = re.match(r'Septuagint-(\w+)-(\d+):(\d+)-grc', cur_sid)
                        if m:
                            bk_full = m.group(1)
                            bk = {'Genesis': 'Gen', 'Ruth': 'Ruth'}.get(bk_full, bk_full)
                            ref = (bk, int(m.group(2)), int(m.group(3)))
                            atoms = partition_ud_sentence(cur_tokens)
                            out[ref].extend(atoms)
                    cur_sid = None
                    cur_tokens = []
                else:
                    parts = line.split('\t')
                    if len(parts) >= 10:
                        tid, form, lemma, upos = parts[0], parts[1], parts[2], parts[3]
                        head = parts[6]
                        deprel = parts[7]
                        # skip multi-word tokens
                        if '-' in tid or '.' in tid:
                            continue
                        try:
                            tid_i = int(tid)
                            head_i = int(head)
                        except ValueError:
                            continue
                        cur_tokens.append({'tid': tid_i, 'form': form, 'upos': upos,
                                           'head': head_i, 'deprel': deprel})
            if cur_sid and cur_tokens:
                m = re.match(r'Septuagint-(\w+)-(\d+):(\d+)-grc', cur_sid)
                if m:
                    bk_full = m.group(1)
                    bk = {'Genesis': 'Gen', 'Ruth': 'Ruth'}.get(bk_full, bk_full)
                    ref = (bk, int(m.group(2)), int(m.group(3)))
                    atoms = partition_ud_sentence(cur_tokens)
                    out[ref].extend(atoms)
    return dict(out)


def partition_ud_sentence(tokens):
    """Partition UD sentence into clause-atoms via dep-tree heuristic.

    Returns: list of clause-atom token lists (PUNCT excluded). Order preserves
    document order of each atom's first token.
    """
    # Index by tid
    by_tid = {t['tid']: t for t in tokens}

    # Identify atom heads:
    #   - root (head == 0)
    #   - parataxis (deprel == 'parataxis')
    #   - conj where parent is root OR parent is itself an atom-head (chain), AND
    #     this conj's subtree contains a verbal element (VERB/AUX) — i.e. it's a clausal conj,
    #     not a nominal/adj conj.
    # To keep nominal conjs OUT, require a verb/aux in the subtree.
    children = defaultdict(list)
    for t in tokens:
        children[t['head']].append(t['tid'])

    def subtree_tids(root_tid):
        out = []
        stack = [root_tid]
        while stack:
            x = stack.pop()
            out.append(x)
            stack.extend(children.get(x, []))
        return out

    def has_verb(tids):
        return any(by_tid[t]['upos'] in ('VERB', 'AUX') for t in tids if t in by_tid)

    atom_heads = set()
    # root
    for t in tokens:
        if t['head'] == 0:
            atom_heads.add(t['tid'])
    # parataxis (always its own atom)
    for t in tokens:
        if t['deprel'] == 'parataxis':
            atom_heads.add(t['tid'])
    # conj chains
    # A conj whose parent is in atom_heads, with verbal subtree
    for t in tokens:
        if t['deprel'] == 'conj' and t['head'] in atom_heads:
            sub = subtree_tids(t['tid'])
            # require it has a finite verbal predicate of its own (not just a nominal conjunct)
            verbal = any(by_tid[x]['upos'] == 'VERB' for x in sub if x in by_tid)
            # OR it has its own AUX + subject — pattern: copula clauses
            has_aux = any(by_tid[x]['upos'] == 'AUX' for x in sub if x in by_tid)
            has_subj = any(by_tid[x]['deprel'] in ('nsubj', 'nsubj:pass', 'csubj') for x in sub if x in by_tid)
            if verbal or (has_aux and has_subj):
                atom_heads.add(t['tid'])
    # Also: ccomp + advcl + acl with their own verb -> separate atom
    # (these are clause complements / circumstantial / relative clauses — clause-atoms in BHSA terms)
    for t in tokens:
        if t['deprel'] in ('ccomp', 'advcl', 'acl', 'acl:relcl', 'csubj'):
            if t['upos'] in ('VERB', 'AUX'):
                atom_heads.add(t['tid'])

    # Now assign each non-punct token to the nearest atom-head ancestor
    def find_atom(tid):
        cur = tid
        seen = set()
        while cur != 0 and cur not in seen:
            seen.add(cur)
            if cur in atom_heads:
                return cur
            if cur in by_tid:
                cur = by_tid[cur]['head']
            else:
                break
        return None

    atoms = defaultdict(list)
    for t in tokens:
        if t['upos'] == 'PUNCT':
            continue
        a = find_atom(t['tid'])
        if a is None:
            # orphan — put in its own atom (rare)
            a = t['tid']
        atoms[a].append(t)

    # Order atoms by first-token tid
    ordered = sorted(atoms.values(), key=lambda lst: min(t['tid'] for t in lst))
    # Each atom is a list of tokens; sort tokens by tid
    ordered = [sorted(lst, key=lambda t: t['tid']) for lst in ordered]
    return ordered


# ---------------------------------------------------------------------------
# Step D + F: Projection + alignment to CenterBLC stream, then scoring
# ---------------------------------------------------------------------------

# Greek normalization: strip diacritics, lowercase final sigma -> sigma
def strip_diacritics(s):
    nfd = unicodedata.normalize('NFD', s)
    no_marks = ''.join(c for c in nfd if not unicodedata.combining(c))
    # final sigma -> sigma
    s2 = no_marks.lower().replace('ς', 'σ')
    return s2


def project_verse(catss_verse, macula_verse_info, lxx_words):
    """
    catss_verse: list of {mt_tokens, lxx_tokens, idx}  (the alignment lines)
    macula_verse_info: {word_to_atom: {wpos: ca_idx}, n_atoms, word_texts}
    lxx_words: list of {text, pos, gid} from CenterBLC

    Strategy:
      1. Walk catss lines, tracking running MT word index. For each line:
         - mt_word_positions = the next len(mt_tokens) MT positions in CATSS order
         - lxx_word_count = len(lxx_tokens) in CATSS, but we need to map those to CenterBLC positions
      2. For each CATSS line, determine the dominant Macula clause-atom for those MT words.
         (If line has multiple, use the first MT word's atom.)
      3. Walk CenterBLC LXX positions, assigning each to a CATSS line by greedy match
         on the normalized Greek surface form (CATSS LXX side is uppercase betacode; CenterBLC
         is unicode Greek). When we can't match, inherit from previous.
      4. Each CenterBLC LXX position gets a projected_atom_idx.

    Returns: list of atom indices, one per LXX position. List of None means projection failed
    for that position; we coerce to previous neighbor.
    """
    # 1. assign MT positions -> CATSS lines, in order
    mt_pos = 0
    catss_with_pos = []
    for line in catss_verse:
        nmt = len(line['mt_tokens'])
        line_mt_positions = list(range(mt_pos + 1, mt_pos + 1 + nmt))
        mt_pos += nmt
        # Map MT positions to clause-atoms via Macula
        catoms = [macula_verse_info['word_to_atom'].get(p) for p in line_mt_positions]
        catoms_clean = [c for c in catoms if c is not None]
        # If this line has 0 MT words (e.g. LXX-only addition --+), atom is None for now
        if catoms_clean:
            atom = catoms_clean[0]  # use first
        else:
            atom = None
        catss_with_pos.append({
            **line,
            'mt_positions': line_mt_positions,
            'atom': atom,
        })

    # 2. Greedy assignment of CenterBLC LXX positions to CATSS lines
    #    via betacode -> Greek transliteration mapping.
    # Build a "target" list: for each CATSS line, expected LXX word count
    # Then assign CenterBLC positions sequentially.
    projected = []
    # Strategy: walk catss lines and consume CenterBLC positions of count len(lxx_tokens)
    # But CATSS counts and CenterBLC counts may differ slightly. Use a sliding pointer:
    centerblc_idx = 0  # 0-based into lxx_words
    last_known_atom = None

    for line in catss_with_pos:
        nl = len(line['lxx_tokens'])
        # Consume nl CenterBLC words
        for _ in range(nl):
            if centerblc_idx >= len(lxx_words):
                break
            atom = line['atom']
            if atom is None:
                atom = last_known_atom  # LXX plus inherits previous
            projected.append(atom)
            if atom is not None:
                last_known_atom = atom
            centerblc_idx += 1

    # If we have leftover CenterBLC positions, inherit last_known_atom
    while centerblc_idx < len(lxx_words):
        projected.append(last_known_atom)
        centerblc_idx += 1

    # Fix any leading Nones with first known atom
    first_known = next((a for a in projected if a is not None), 1)
    projected = [a if a is not None else first_known for a in projected]

    return projected


def align_centerblc_to_ud(lxx_words, ud_sentences):
    """
    Align CenterBLC LXX positions to UD-PTNK positions per-verse, and return:
      gold_partition: list where gold_partition[i] = sentence_idx (1-based) for LXX position i+1
    Uses surface-form matching with diacritics stripped, plus greedy linear alignment.

    Returns (gold_partition, ok_flag, n_unmatched_lxx)
    """
    # Flatten UD tokens with their sentence index
    ud_flat = []
    for s_idx, sent in enumerate(ud_sentences):
        for tok in sent:
            ud_flat.append({'form_norm': strip_diacritics(tok['form']), 'sent': s_idx + 1, 'orig': tok['form']})
    # CenterBLC normalized
    cb_norm = [strip_diacritics(w['text']) for w in lxx_words]

    # Greedy linear: pointer p over ud_flat, walk through cb_norm
    p = 0
    n_unmatched = 0
    partition = []
    for cb_form in cb_norm:
        if p < len(ud_flat) and ud_flat[p]['form_norm'] == cb_form:
            partition.append(ud_flat[p]['sent'])
            p += 1
        else:
            # Try lookahead within next 3 UD tokens
            found = False
            for la in range(1, 4):
                if p + la < len(ud_flat) and ud_flat[p + la]['form_norm'] == cb_form:
                    p += la
                    partition.append(ud_flat[p]['sent'])
                    p += 1
                    found = True
                    break
            if not found:
                # inherit previous
                if partition:
                    partition.append(partition[-1])
                else:
                    partition.append(1)
                n_unmatched += 1
    ok = (n_unmatched <= max(1, len(cb_norm) // 5))
    return partition, ok, n_unmatched


def jaccard(setA, setB):
    if not setA and not setB:
        return 1.0
    inter = len(setA & setB)
    union = len(setA | setB)
    return inter / union if union else 0.0


def score_verse(projected, gold_partition):
    """Compare two partitions of the same list (LXX positions).

    Returns metrics dict."""
    n = min(len(projected), len(gold_partition))
    projected = projected[:n]
    gold = gold_partition[:n]
    # Group LXX positions by projected atom and by gold atom
    proj_groups = defaultdict(set)
    gold_groups = defaultdict(set)
    for i, (p, g) in enumerate(zip(projected, gold)):
        proj_groups[p].add(i)
        gold_groups[g].add(i)
    # Cardinality
    n_proj = len(proj_groups)
    n_gold = len(gold_groups)
    card_match = (n_proj == n_gold)
    # Per-gold-atom: best Jaccard against any projected atom
    per_gold_jaccards = []
    for g_atom, g_set in gold_groups.items():
        best = max((jaccard(g_set, p_set) for p_set in proj_groups.values()), default=0.0)
        per_gold_jaccards.append(best)
    mean_jaccard = sum(per_gold_jaccards) / len(per_gold_jaccards) if per_gold_jaccards else 0.0
    # Exact partition match
    exact = (card_match and all(j == 1.0 for j in per_gold_jaccards))
    return {
        'n_lxx': n,
        'n_proj_atoms': n_proj,
        'n_gold_atoms': n_gold,
        'card_match': card_match,
        'mean_per_gold_jaccard': mean_jaccard,
        'exact_match': exact,
        'per_gold_jaccards': per_gold_jaccards,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print('Loading CenterBLC LXX word stream...', flush=True)
    lxx_stream = load_lxx_word_stream()
    print(f'  loaded {sum(len(v) for v in lxx_stream.values()):,} LXX words across {len(lxx_stream):,} verses')

    print('Parsing CATSS Genesis + Ruth...', flush=True)
    catss_gen = parse_catss('01.Genesis.par')
    catss_ruth = parse_catss('10.Ruth.par')
    print(f'  Gen verses: {len(catss_gen)}, Ruth verses: {len(catss_ruth)}')

    print('Loading Macula-Hebrew Gen + Ruth...', flush=True)
    macula_gen = load_macula_clause_atoms('-Gen-')
    macula_ruth = load_macula_clause_atoms('-Rut-')
    print(f'  Gen verses with clause-atoms: {len(macula_gen)}, Ruth: {len(macula_ruth)}')

    print('Loading UD-PTNK gold...', flush=True)
    ud_gold = load_ud_gold()
    print(f'  UD verses: {len(ud_gold)}')
    # split by book
    ud_gen_verses = [k for k in ud_gold if k[0] == 'Gen']
    ud_ruth_verses = [k for k in ud_gold if k[0] == 'Ruth']
    print(f'  UD Gen verses: {len(ud_gen_verses)}, UD Ruth verses: {len(ud_ruth_verses)}')

    # Project + score each verse
    print('\nProjecting + scoring...', flush=True)
    all_scores = {}
    sample_traces = []  # for report
    skipped_reasons = Counter()

    target_refs = sorted(ud_gold.keys())

    for ref in target_refs:
        bk, ch, vs = ref
        if bk == 'Gen':
            catss = catss_gen.get(ref)
            macula = macula_gen.get(ref)
        elif bk == 'Ruth':
            catss = catss_ruth.get(ref)
            macula = macula_ruth.get(ref)
        else:
            skipped_reasons['unsupported_book'] += 1
            continue
        if catss is None:
            skipped_reasons['no_catss'] += 1
            continue
        if macula is None:
            skipped_reasons['no_macula'] += 1
            continue
        lxx_words = lxx_stream.get(ref)
        if not lxx_words:
            skipped_reasons['no_lxx_stream'] += 1
            continue
        ud_sentences = ud_gold[ref]
        if not ud_sentences:
            skipped_reasons['no_gold'] += 1
            continue

        # Align CenterBLC LXX positions to UD sentences (gold partition)
        gold_partition, gold_ok, n_unmatched = align_centerblc_to_ud(lxx_words, ud_sentences)
        if not gold_ok:
            skipped_reasons['gold_align_failed'] += 1
            # Still continue but flag
        # Project
        projected = project_verse(catss, macula, lxx_words)
        # Score
        score = score_verse(projected, gold_partition)
        score['gold_align_unmatched'] = n_unmatched
        score['gold_align_ok'] = gold_ok
        all_scores[f'{bk} {ch}:{vs}'] = score

        # Pick some sample traces (first verse of each chapter for Gen, all Ruth 1)
        if (bk == 'Gen' and ch == 1 and vs in (1, 2, 3)) or \
           (bk == 'Gen' and (ch, vs) in [(22, 1), (37, 1), (50, 1)]) or \
           (bk == 'Ruth' and (ch, vs) in [(1, 1), (1, 4), (3, 1)]):
            sample_traces.append({
                'ref': f'{bk} {ch}:{vs}',
                'catss_lines': [
                    {'idx': i, 'mt_raw': L['mt_raw'][:80], 'lxx_raw': L['lxx_raw'][:80],
                     'mt_n': len(L['mt_tokens']), 'lxx_n': len(L['lxx_tokens'])}
                    for i, L in enumerate(catss)
                ],
                'macula_atoms': macula['n_atoms'],
                'macula_word_to_atom': macula['word_to_atom'],
                'lxx_words': [w['text'] for w in lxx_words],
                'gold_partition': gold_partition,
                'gold_sentences': [' '.join(t['form'] for t in s) for s in ud_sentences],
                'gold_n_atoms': len(ud_sentences),
                'projected': projected,
                'projected_n_atoms': score['n_proj_atoms'],
                'score': {k: v for k, v in score.items() if k != 'per_gold_jaccards'},
            })

    print(f'  scored verses: {len(all_scores)}')
    print(f'  skipped: {dict(skipped_reasons)}')

    # Aggregate
    by_book = defaultdict(list)
    for ref_str, sc in all_scores.items():
        bk = ref_str.split()[0]
        by_book[bk].append(sc)

    summary = {}
    for bk, scs in by_book.items():
        n = len(scs)
        exact = sum(1 for s in scs if s['exact_match'])
        card = sum(1 for s in scs if s['card_match'])
        mean_j = sum(s['mean_per_gold_jaccard'] for s in scs) / n if n else 0.0
        # Distribution of card delta
        deltas = Counter(s['n_proj_atoms'] - s['n_gold_atoms'] for s in scs)
        summary[bk] = {
            'n_verses': n,
            'exact_match': exact,
            'exact_pct': exact / n * 100 if n else 0,
            'card_match': card,
            'card_pct': card / n * 100 if n else 0,
            'mean_per_gold_jaccard': mean_j,
            'cardinality_delta_dist': dict(sorted(deltas.items())),
        }

    # Global
    all_sc = list(all_scores.values())
    n = len(all_sc)
    summary['ALL'] = {
        'n_verses': n,
        'exact_match': sum(1 for s in all_sc if s['exact_match']),
        'exact_pct': sum(1 for s in all_sc if s['exact_match']) / n * 100 if n else 0,
        'card_match': sum(1 for s in all_sc if s['card_match']),
        'card_pct': sum(1 for s in all_sc if s['card_match']) / n * 100 if n else 0,
        'mean_per_gold_jaccard': sum(s['mean_per_gold_jaccard'] for s in all_sc) / n if n else 0.0,
    }

    # Write outputs
    with open(os.path.join(OUT_DIR, 'verse_scores.json'), 'w', encoding='utf-8') as f:
        json.dump({'per_verse': all_scores, 'summary': summary,
                   'skipped': dict(skipped_reasons), 'samples': sample_traces}, f,
                  ensure_ascii=False, indent=1, default=str)

    print('\n=== SUMMARY ===')
    for bk, s in summary.items():
        print(f'{bk}: n={s["n_verses"]}, exact={s.get("exact_pct", 0):.1f}%, '
              f'card-match={s.get("card_pct", 0):.1f}%, mean-Jaccard={s["mean_per_gold_jaccard"]:.3f}')

    return summary, all_scores, sample_traces


if __name__ == '__main__':
    main()
