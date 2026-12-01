"""
align_brenton.py  --  align Brenton English spans to Greek ATU lines for one chapter.

Usage:
    py -3 scripts/align_brenton.py <grk_file> <eng_file>

Output (stdout): JSON with keys:
    verses        - list of {ref, grk_lines, eng_lines_orig, eng_full}
    (for inspection; the actual write is done by align_brenton_write.py)
"""

import re, sys, json
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def parse_file(path):
    verses = {}
    order = []
    current_ref = None
    current_lines = []
    with open(path, encoding='utf-8') as f:
        for raw in f:
            line = raw.rstrip('\n')
            if re.match(r'^\d+:\d+$', line.strip()):
                if current_ref is not None:
                    verses[current_ref] = current_lines
                current_ref = line.strip()
                order.append(current_ref)
                current_lines = []
            elif current_ref is not None:
                stripped = line.strip()
                if stripped:
                    current_lines.append(stripped)
    if current_ref is not None:
        verses[current_ref] = current_lines
    return verses, order


def main():
    grk_path = sys.argv[1]
    eng_path = sys.argv[2]
    grk_verses, order = parse_file(grk_path)
    eng_verses, _ = parse_file(eng_path)

    result = []
    for ref in order:
        grk_lines = grk_verses.get(ref, [])
        eng_lines = eng_verses.get(ref, [])
        eng_full = ' '.join(eng_lines)
        result.append({
            'ref': ref,
            'grk_n': len(grk_lines),
            'grk_lines': grk_lines,
            'eng_n': len(eng_lines),
            'eng_lines_orig': eng_lines,
            'eng_full': eng_full,
        })
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
