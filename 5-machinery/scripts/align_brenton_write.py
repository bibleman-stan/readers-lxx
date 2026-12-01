"""
align_brenton_write.py

Hardcoded alignment for Genesis 18 based on manual semantic mapping.
Reads both files to verify token-exact matches, then writes the result.

Usage:
    py -3 scripts/align_brenton_write.py
"""

import re, sys
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ENG_PATH = "C:/Users/bibleman/repos/readers-lxx/data/text-files/v1.5/eng-brenton/01-genesis/genesis-18.txt"
GRK_PATH = "C:/Users/bibleman/repos/readers-lxx/data/text-files/v1.5/grk/01-genesis/genesis-18.txt"


def normalize(text):
    """Lowercase, keep only a-z0-9."""
    return re.sub(r'[^a-z0-9]', '', text.lower())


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


# -----------------------------------------------------------------------
# MANUAL ALIGNMENT: (ref, [span_for_grk_line_1, span_for_grk_line_2, ...])
# Each span is the Brenton text for that Greek ATU line,
# using "" if the Greek has no distinct English match (Brenton coarser).
# Word order is preserved exactly from the full Brenton verse.
# -----------------------------------------------------------------------

ALIGNED = {
    # 1 grk line → 1 eng span (trivial)
    "18:1": [
        "And God appeared to him by the oak of Mambre, as he sat by the door of his tent at noon."
    ],

    # 4 grk lines:
    # ἀναβλέψας...εἶδεν  → And he lifted up his eyes and beheld,
    # καὶ ἰδοὺ τρεῖς...ἐπάνω αὐτοῦ → and lo! three men stood before him;
    # καὶ ἰδὼν προσέδραμεν...σκηνῆς αὐτοῦ → and having seen them he ran to meet them from the door of his tent,
    # καὶ προσεκύνησεν ἐπὶ τὴν γῆν → and did obeisance to the ground.
    "18:2": [
        "And he lifted up his eyes and beheld,",
        "and lo! three men stood before him;",
        "and having seen them he ran to meet them from the door of his tent,",
        "and did obeisance to the ground.",
    ],

    # 1 grk line → 1 eng span
    "18:3": [
        "And he said, Lord, if indeed I have found grace in thy sight, pass not by thy servant."
    ],

    # 3 grk lines:
    # λημφθήτω δὴ ὕδωρ → Let water now be brought,
    # καὶ νιψάτωσαν τοὺς πόδας ὑμῶν → and let them wash your feet,
    # καὶ καταψύξατε ὑπὸ τὸ δένδρον → and do ye refresh yourselves under the tree.
    "18:4": [
        "Let water now be brought,",
        "and let them wash your feet,",
        "and do ye refresh yourselves under the tree.",
    ],

    # 6 grk lines:
    # καὶ λήμψομαι ἄρτον → And I will bring bread,
    # καὶ φάγεσθε → and ye shall eat,
    # καὶ μετὰ τοῦτο παρελεύσεσθε εἰς τὴν ὁδὸν ὑμῶν → and after this ye shall depart on your journey,
    # οὗ εἵνεκεν ἐξεκλίνατε πρὸς τὸν παῖδα ὑμῶν → on account of which refreshment ye have turned aside to your servant.
    # καὶ εἶπαν, οὕτως ποίησον → And he said, So do,
    # καθὼς εἴρηκας → as thou hast said.
    "18:5": [
        "And I will bring bread,",
        "and ye shall eat,",
        "and after this ye shall depart on your journey,",
        "on account of which refreshment ye have turned aside to your servant.",
        "And he said, So do,",
        "as thou hast said.",
    ],

    # 2 grk lines:
    # καὶ ἔσπευσεν Ἁβραὰμ ἐπὶ τὴν σκηνὴν πρὸς Σάρραν → And Abraam hasted to the tent to Sarrha,
    # καὶ εἶπεν αὐτῇ σπεῦσον...ἐγκρυφίας → and said to her, Hasten, and knead three measures of fine flour, and make cakes.
    "18:6": [
        "And Abraam hasted to the tent to Sarrha,",
        "and said to her, Hasten, and knead three measures of fine flour, and make cakes.",
    ],

    # 4 grk lines:
    # καὶ εἰς τὰς βόας ἔδραμεν Ἁβραὰμ → And Abraam ran to the kine,
    # καὶ ἔλαβεν μοσχάριον ἁπαλὸν καὶ καλὸν → and took a young calf, tender and good,
    # καὶ ἔδωκεν τῷ παιδί → and gave it to his servant,
    # καὶ ἐτάχυνεν τοῦ ποιῆσαι αὐτό → and he hasted to dress it.
    "18:7": [
        "And Abraam ran to the kine,",
        "and took a young calf, tender and good,",
        "and gave it to his servant,",
        "and he hasted to dress it.",
    ],

    # 4 grk lines:
    # ἔλαβεν δὲ βούτυρον καὶ γάλα καὶ τὸ μοσχάριον, ὃ ἐποίησεν → And he took butter and milk, and the calf which he had dressed;
    # καὶ παρέθηκεν αὐτοῖς → and he set them before them,
    # καὶ ἐφάγοσαν → and they did eat,
    # αὐτὸς δὲ παρειστήκει αὐτοῖς ὑπὸ τὸ δένδρον → and he stood by them under the tree.
    "18:8": [
        "And he took butter and milk, and the calf which he had dressed;",
        "and he set them before them,",
        "and they did eat,",
        "and he stood by them under the tree.",
    ],

    # 2 grk lines:
    # εἶπεν δὲ πρὸς αὐτόν, ποῦ Σάρρα ἡ γυνή σου → And he said to him, Where is Sarrha thy wife?
    # ὁ δὲ ἀποκριθεὶς εἶπεν ἰδοὺ ἐν τῇ σκηνῇ → And he answered and said, Behold! in the tent.
    "18:9": [
        "And he said to him, Where is Sarrha thy wife?",
        "And he answered and said, Behold! in the tent.",
    ],

    # 3 grk lines:
    # εἶπεν δέ, ἐπαναστρέφων ἥξω πρὸς σὲ κατὰ τὸν καιρὸν τοῦτον εἰς ὥρας
    #   → And he said, I will return and come to thee according to this period seasonably,
    # καὶ ἕξει υἱὸν Σάρρα ἡ γυνή σου → and Sarrha thy wife shall have a son;
    # Σάρρα δὲ ἤκουσεν πρὸς τῇ θύρᾳ τῆς σκηνῆς, οὖσα ὄπισθεν αὐτοῦ
    #   → and Sarrha heard at the door of the tent, being behind him.
    "18:10": [
        "And he said, I will return and come to thee according to this period seasonably,",
        "and Sarrha thy wife shall have a son;",
        "and Sarrha heard at the door of the tent, being behind him.",
    ],

    # 2 grk lines:
    # Ἁβραὰμ δὲ καὶ Σάρρα πρεσβύτεροι προβεβηκότες ἡμερῶν
    #   → And Abraam and Sarrha were old, advanced in days,
    # ἐξέλιπεν δὲ Σάρρα γίνεσθαι τὰ γυναικεῖα
    #   → and the custom of women ceased with Sarrha.
    "18:11": [
        "And Abraam and Sarrha were old, advanced in days,",
        "and the custom of women ceased with Sarrha.",
    ],

    # 1 grk line → 1 eng span
    "18:12": [
        "And Sarrha laughed in herself, saying, The thing has not as yet happened to me, even until now, and my lord is old."
    ],

    # 2 grk lines:
    # καὶ εἶπεν κύριος πρὸς Ἁβραάμ, τί ὅτι ἐγέλασεν...τέξομαι
    #   → And the Lord said to Abraam, Why is it that Sarrha has laughed in herself, saying, Shall I then indeed bear?
    # ἐγὼ δὲ γεγήρακα → but I am grown old.
    "18:13": [
        "And the Lord said to Abraam, Why is it that Sarrha has laughed in herself, saying, Shall I then indeed bear?",
        "but I am grown old.",
    ],

    # 3 grk lines:
    # μὴ ἀδυνατεῖ παρὰ τῷ θεῷ ῥῆμα → Shall anything be impossible with the Lord?
    # εἰς τὸν καιρὸν τοῦτον ἀναστρέψω πρὸς σὲ εἰς ὥρας → At this time I will return to thee seasonably,
    # καὶ ἔσται τῇ Σάρρα υἱός → and Sarrha shall have a son.
    "18:14": [
        "Shall anything be impossible with the Lord?",
        "At this time I will return to thee seasonably,",
        "and Sarrha shall have a son.",
    ],

    # 4 grk lines:
    # ἠρνήσατο δὲ Σάρρα λέγουσα, οὐκ ἐγέλασα → But Sarrha denied, saying, I did not laugh,
    # ἐφοβήθη γάρ → for she was afraid.
    # καὶ εἶπεν, οὐχί → And he said to her, Nay,
    # ἀλλὰ ἐγέλασας → but thou didst laugh.
    "18:15": [
        "But Sarrha denied, saying, I did not laugh,",
        "for she was afraid.",
        "And he said to her, Nay,",
        "but thou didst laugh.",
    ],

    # 2 grk lines:
    # ἐξαναστάντες δὲ ἐκεῖθεν...Γομόρρας → And the men having risen up from thence looked towards Sodom and Gomorrha.
    # Ἁβραὰμ δὲ συνεπορεύετο... → And Abraam went with them, attending them on their journey.
    "18:16": [
        "And the men having risen up from thence looked towards Sodom and Gomorrha.",
        "And Abraam went with them, attending them on their journey.",
    ],

    # 1 grk line → 1 eng span
    "18:17": [
        "And the Lord said, Shall I hide from Abraam my servant what things I intend to do?"
    ],

    # 2 grk lines:
    # Ἁβραὰμ δὲ γινόμενος ἔσται εἰς ἔθνος μέγα καὶ πολύ
    #   → But Abraam shall become a great and populous nation,
    # καὶ ἐνευλογηθήσονται ἐν αὐτῷ πάντα τὰ ἔθνη τῆς γῆς
    #   → and in him shall all the nations of the earth be blest.
    "18:18": [
        "But Abraam shall become a great and populous nation,",
        "and in him shall all the nations of the earth be blest.",
    ],

    # 3 grk lines:
    # ᾔδειν γὰρ ὅτι συντάξει τοῖς υἱοῖς αὐτοῦ καὶ τῷ οἴκῳ αὐτοῦ μετ᾿ αὐτόν
    #   → For I know that he will order his sons, and his house after him,
    # καὶ φυλάξουσιν τὰς ὁδοὺς κυρίου ποιεῖν δικαιοσύνην καὶ κρίσιν
    #   → and they will keep the ways of the Lord, to do justice and judgment,
    # ὅπως ἄν ἐπαγάγῃ κύριος ἐπὶ Ἁβραὰμ πάντα, ὅσα ἐλάλησεν πρὸς αὐτόν
    #   → that the Lord may bring upon Abraam all things whatsoever he has spoken to him.
    "18:19": [
        "For I know that he will order his sons, and his house after him,",
        "and they will keep the ways of the Lord, to do justice and judgment,",
        "that the Lord may bring upon Abraam all things whatsoever he has spoken to him.",
    ],

    # 1 grk line → 1 eng span
    "18:20": [
        "And the Lord said, The cry of Sodom and Gomorrha has been increased towards me, and their sins are very great."
    ],

    # 2 grk lines:
    # καταβὰς οὖν ὄψομαι εἰ κατὰ τὴν κραυγὴν...εἰ δὲ μή
    #   → I will therefore go down and see, if they completely correspond with the cry which comes to me, and if not,
    # ἵνα γνῶ → that I may know.
    "18:21": [
        "I will therefore go down and see, if they completely correspond with the cry which comes to me, and if not,",
        "that I may know.",
    ],

    # 2 grk lines:
    # καὶ ἀποστρέψαντες ἐκεῖθεν οἱ ἄνδρες ἦλθον εἰς Σόδομα
    #   → And the men having departed thence, came to Sodom;
    # Ἁβραὰμ δὲ ἦν ἑστηκὼς ἐναντίον κυρίου
    #   → and Abraam was still standing before the Lord.
    "18:22": [
        "And the men having departed thence, came to Sodom;",
        "and Abraam was still standing before the Lord.",
    ],

    # 2 grk lines:
    # καὶ ἐγγίσας Ἁβραὰμ εἶπεν, μὴ συναπολέσῃς δίκαιον μετὰ ἀσεβοῦς
    #   → And Abraam drew nigh and said, Wouldest thou destroy the righteous with the wicked,
    # καὶ ἔσται ὁ δίκαιος ὡς ὁ ἀσεβής
    #   → and shall the righteous be as the wicked?
    "18:23": [
        "And Abraam drew nigh and said, Wouldest thou destroy the righteous with the wicked,",
        "and shall the righteous be as the wicked?",
    ],

    # 3 grk lines:
    # ἐὰν ὦσιν πεντήκοντα δίκαιοι ἐν τῇ πόλει → Should there be fifty righteous in the city,
    # ἀπολεῖς αὐτούς → wilt thou destroy them?
    # οὐκ ἀνήσεις πάντα τὸν τόπον...εἰ ὦσιν ἐν αὐτῇ
    #   → wilt thou not spare the whole place for the sake of the fifty righteous, if they be in it?
    "18:24": [
        "Should there be fifty righteous in the city,",
        "wilt thou destroy them?",
        "wilt thou not spare the whole place for the sake of the fifty righteous, if they be in it?",
    ],

    # 3 grk lines:
    # μηδαμῶς σὺ ποιήσεις...ὁ δίκαιος ὡς ὁ ἀσεβής
    #   → By no means shalt thou do as this thing is so as to destroy the righteous with the wicked, so the righteous shall be as the wicked:
    # μηδαμῶς → by no means.
    # ὁ κρίνων πᾶσαν τὴν γῆν οὐ ποιήσεις κρίσιν
    #   → Thou that judgest the whole earth, shalt thou not do right?
    "18:25": [
        "By no means shalt thou do as this thing is so as to destroy the righteous with the wicked, so the righteous shall be as the wicked:",
        "by no means.",
        "Thou that judgest the whole earth, shalt thou not do right?",
    ],

    # 1 grk line → 1 eng span
    "18:26": [
        "And the Lord said, If there should be in Sodom fifty righteous in the city, I will spare the whole city, and the whole place for their sakes."
    ],

    # 2 grk lines:
    # καὶ ἀποκριθεὶς Ἁβραὰμ εἶπεν, νῦν ἠρξάμην λαλῆσαι πρὸς τὸν κύριον
    #   → And Abraam answered and said, Now I have begun to speak to my Lord,
    # ἐγὼ δέ εἰμι γῆ καὶ σποδός → and I am earth and ashes.
    "18:27": [
        "And Abraam answered and said, Now I have begun to speak to my Lord,",
        "and I am earth and ashes.",
    ],

    # 3 grk lines:
    # ἐὰν δὲ ἐλαττονωθῶσιν...ἀπολεῖς ἕνεκεν τῶν πέντε πᾶσαν τὴν πόλιν
    #   → But if the fifty righteous should be diminished to forty-five, wilt thou destroy the whole city because of the five wanting?
    # καὶ εἶπεν, οὐ μὴ ἀπολέσω → And he said, I will not destroy it,
    # ἐὰν εὕρω ἐκεῖ τεσσαράκοντα πέντε → if I should find there forty-five.
    "18:28": [
        "But if the fifty righteous should be diminished to forty-five, wilt thou destroy the whole city because of the five wanting?",
        "And he said, I will not destroy it,",
        "if I should find there forty-five.",
    ],

    # 3 grk lines:
    # καὶ προσέθηκεν ἔτι λαλῆσαι πρὸς αὐτὸν → And he continued to speak to him still,
    # καὶ εἶπεν, ἐὰν δὲ εὑρεθῶσιν ἐκεῖ τεσσαράκοντα
    #   → and said, But if there should be found there forty?
    # καὶ εἶπεν, οὐ μὴ ἀπολέσω ἕνεκεν τῶν τεσσαράκοντα
    #   → And he said, I will not destroy it for the forty's sake.
    "18:29": [
        "And he continued to speak to him still,",
        "and said, But if there should be found there forty?",
        "And he said, I will not destroy it for the forty's sake.",
    ],

    # 5 grk lines:
    # καὶ εἶπεν, μή τι, κύριε → And he said, Will there be anything against me, Lord,
    # ἐὰν λαλήσω → if I shall speak?
    # ἐὰν δὲ εὑρεθῶσιν ἐκεῖ τριάκοντα → but if there be found there thirty?
    # καὶ εἶπεν, οὐ μὴ ἀπολέσω → And he said, I will not destroy it
    # ἐὰν εὕρω ἐκεῖ τριάκοντα → for the thirty's sake.
    "18:30": [
        "And he said, Will there be anything against me, Lord,",
        "if I shall speak?",
        "but if there be found there thirty?",
        "And he said, I will not destroy it",
        "for the thirty's sake.",
    ],

    # 3 grk lines:
    # καὶ εἶπεν, ἐπειδὴ ἔχω λαλῆσαι πρὸς τὸν κύριον
    #   → And he said, Since I am able to speak to the Lord,
    # ἐὰν δὲ εὑρεθῶσιν ἐκεῖ εἴκοσι → what if there should be found there twenty?
    # καὶ εἶπεν, οὐ μὴ ἀπολέσω ἕνεκεν τῶν εἴκοσι
    #   → And he said, I will not destroy it, if I should find there twenty.
    "18:31": [
        "And he said, Since I am able to speak to the Lord,",
        "what if there should be found there twenty?",
        "And he said, I will not destroy it, if I should find there twenty.",
    ],

    # 4 grk lines:
    # καὶ εἶπεν, μή τι, κύριε → And he said, Will there be anything against me, Lord,
    # ἐὰν λαλήσω ἔτι ἅπαξ → if I speak yet once?
    # ἐὰν δὲ εὑρεθῶσιν ἐκεῖ δέκα → but if there should be found there ten?
    # καὶ εἶπεν, οὐ μὴ ἀπολέσω ἕνεκεν τῶν δέκα
    #   → And he said, I will not destroy it for the ten's sake.
    "18:32": [
        "And he said, Will there be anything against me, Lord,",
        "if I speak yet once?",
        "but if there should be found there ten?",
        "And he said, I will not destroy it for the ten's sake.",
    ],

    # 3 grk lines:
    # ἀπῆλθεν δὲ κύριος → And the Lord departed,
    # ὡς ἐπαύσατο λαλῶν τῷ Ἁβραάμ → when he left off speaking to Abraam,
    # καὶ Ἁβραὰμ ἀπέστρεψεν εἰς τὸν τόπον αὐτοῦ → and Abraam returned to his place.
    "18:33": [
        "And the Lord departed,",
        "when he left off speaking to Abraam,",
        "and Abraam returned to his place.",
    ],
}


def main():
    grk_verses, order = parse_file(GRK_PATH)
    eng_verses, _ = parse_file(ENG_PATH)

    token_fail = []
    granularity_flag = []
    final_spans = {}

    for ref in order:
        grk_lines = grk_verses.get(ref, [])
        eng_orig_lines = eng_verses.get(ref, [])
        eng_full_orig = ' '.join(eng_orig_lines)

        proposed = ALIGNED.get(ref)

        if proposed is None:
            # no alignment attempt; keep original
            token_fail.append(ref)
            final_spans[ref] = eng_orig_lines
            continue

        # verify line count matches grk
        if len(proposed) != len(grk_lines):
            print(f"ERROR: {ref} grk has {len(grk_lines)} lines but alignment has {len(proposed)}", file=sys.stderr)
            token_fail.append(ref)
            final_spans[ref] = eng_orig_lines
            continue

        # token-exact check
        proposed_concat = ' '.join(s for s in proposed if s)
        norm_proposed = normalize(proposed_concat)
        norm_orig = normalize(eng_full_orig)

        if norm_proposed != norm_orig:
            print(f"TOKEN FAIL {ref}:", file=sys.stderr)
            print(f"  orig:     {norm_orig[:120]}", file=sys.stderr)
            print(f"  proposed: {norm_proposed[:120]}", file=sys.stderr)
            token_fail.append(ref)
            final_spans[ref] = eng_orig_lines
            continue

        # check granularity: if grk has more lines than distinct non-empty spans → coarser
        non_empty = [s for s in proposed if s]
        if len(non_empty) < len(grk_lines):
            granularity_flag.append(ref)

        final_spans[ref] = proposed

    # build output
    lines_out = []
    for ref in order:
        lines_out.append(ref)
        spans = final_spans[ref]
        for span in spans:
            lines_out.append(span)
        lines_out.append('')  # blank line between verses

    output = '\n'.join(lines_out) + '\n'

    with open(ENG_PATH, 'w', encoding='utf-8') as f:
        f.write(output)

    print(f"chapter: 01-genesis/genesis-18.txt")
    print(f"verses:  {len(order)}")
    print(f"token_fail: {token_fail}")
    print(f"granularity_flag: {granularity_flag}")
    print(f"wrote: True")


if __name__ == '__main__':
    main()
