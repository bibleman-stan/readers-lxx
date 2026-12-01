"""
Align Brenton English spans to Greek ATU lines for Ruth 2.
Token-exact verification: concatenated spans must normalize to the original verse text.
"""
import re
import sys
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def normalize(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())

# Full Brenton verse texts (original, concatenated from current file)
verses_brenton = {
    "2:1": "And Noemin had a friend an acquaintance of her husband, and the man was a mighty man of the kindred of Elimelech, and his name was Booz.",
    "2:2": "And Ruth the Moabitess said to Noemin, Let me go now to the field, and I will glean among the ears behind the man with whomsoever I shall find favour: and she said to her, Go, daughter.",
    "2:3": "And she went; and came and gleaned in the field behind the reapers; and she happened by chance to come on a portion of the land of Booz, of the kindred of Elimelech.",
    "2:4": "And, behold, Booz came from Bethleem, and said to the reapers, The Lord be with you: and they said to him, The Lord bless thee.",
    "2:5": "And Booz said to his servant who was set over the reapers, Whose is this damsel?",
    "2:6": "And his servant who was set over the reapers answered and said, It is the Moabitish damsel who returned with Noemin out of the land of Moab.",
    "2:7": "And she said, I pray you, let me glean and gather among the sheaves after the reapers: and she came and stood from morning till evening, and rested not even a little in the field.",
    "2:8": "And Booz said to Ruth, Hast thou not heard, my daughter? go not to glean in another field; and depart not thou hence, join thyself here with my damsels.",
    "2:9": "Let thine eyes be on the field where my men shall reap, and thou shalt go after them: behold, I have charged the young men not to touch thee: and when thou shalt thirst, then thou shalt go to the vessels, and drink of that which the young men shall have drawn.",
    "2:10": "And she fell upon her face, and did reverence to the ground, and said to him, How is it that I have found grace in thine eyes, that thou shouldest take notice of me, whereas I am a stranger?",
    "2:11": "And Booz answered and said to her, It has fully been told me how thou hast dealt with thy mother-in-law after the death of thy husband; and how thou didst leave thy father and thy mother, and the land of thy birth, and camest to a people whom thou knewest not before.",
    "2:12": "The Lord recompense thy work: may a full reward be given thee of the Lord God of Israel, to whom thou hast come to trust under his wings.",
    "2:13": "And she said, Let me find grace in thy sight, my lord, because thou hast comforted me, and because thou hast spoken kindly to thy handmaid, and behold, I shall be as one of thy servants.",
    "2:14": "And Booz said to her, Now it is time to eat; come hither, and thou shalt eat of the bread, and thou shalt dip thy morsel in the vinegar: and Ruth sat by the side of the reapers, and Booz handed her meal, and she ate, and was satisfied, and left.",
    "2:15": "And she rose up to glean; and Booz charged his young men, saying, Let her even glean among the sheaves, and reproach her not.",
    "2:16": "And do ye by all means carry it for her, and ye shall surely let fall for her some of that which is heaped up; and let her eat, and glean, and rebuke her not.",
    "2:17": "So she gleaned in the field till evening, and beat out that she had gleaned, and it was about an ephah of barley.",
    "2:18": "And she took it up, and went into the city: and her mother-in-law saw what she had gleaned, and Ruth brought forth and gave to her the food which she had left from what she had been satisfied with.",
    "2:19": "And her mother-in-law said to her, Where hast thou gleaned to-day, and where hast thou wrought? blessed be he that took notice of thee. And Ruth told her mother-in-law where she had wrought, and said, The name of the man with whom I wrought to-day is Booz.",
    "2:20": "And Noemin said to her daughter-in-law, Blessed is he of the Lord, because he has not failed in his mercy with the living and with the dead: and Noemin said to her, The man is near akin to us, he is one of our relations.",
    "2:21": "And Ruth said to her mother-in-law, Yea, he said also to me, Keep close to my damsels, until the men shall have finished all my reaping.",
    "2:22": "And Noemin said to Ruth her daughter-in-law, It is well, daughter, that thou wentest out with his damsels; thus they shall not meet thee in another field.",
    "2:23": "And Ruth joined herself to the damsels of Booz to glean until they had finished the barley-harvest and the wheat-harvest.",
}

# Proposed alignments: ref -> list of English spans (one per Greek ATU line)
# Greek line count per verse:
# 2:1=1, 2:2=3, 2:3=3, 2:4=3, 2:5=1, 2:6=2, 2:7=4, 2:8=4, 2:9=8
# 2:10=4, 2:11=2, 2:12=3, 2:13=4, 2:14=9, 2:15=3, 2:16=5, 2:17=3
# 2:18=5, 2:19=6, 2:20=4, 2:21=2, 2:22=1, 2:23=3

proposed_alignments = {
    # 2:1 — 1 Greek line, whole verse
    "2:1": [
        "And Noemin had a friend an acquaintance of her husband, and the man was a mighty man of the kindred of Elimelech, and his name was Booz.",
    ],

    # 2:2 — 3 Greek lines
    # Line1: καὶ εἶπεν Ῥοὺθ ἡ Μωαβῖτις πρὸς Νωεμίν, πορευθῶ δὴ εἰς ἀγρὸν καὶ συνάξω ἐν τοῖς στάχυσιν
    #   = And Ruth the Moabitess said to Noemin, Let me go now to the field, and I will glean among the ears
    # Line2: κατόπισθεν οὗ ἐὰν εὕρω χάριν ἐν ὀφθαλμοῖς αὐτοῦ.
    #   = behind the man with whomsoever I shall find favour:
    # Line3: εἶπεν δὲ αὐτῇ, πορεύου θύγατερ.
    #   = and she said to her, Go, daughter.
    "2:2": [
        "And Ruth the Moabitess said to Noemin, Let me go now to the field, and I will glean among the ears",
        "behind the man with whomsoever I shall find favour:",
        "and she said to her, Go, daughter.",
    ],

    # 2:3 — 3 Greek lines
    # Line1: καὶ ἐπορεύθη = And she went;
    # Line2: καὶ συνέλεξεν ἐν τῷ ἀγρῷ κατόπισθεν τῶν θεριζόντων· = and came and gleaned in the field behind the reapers;
    # Line3: καὶ περιέπεσεν... Ἀβιμέλεχ. = and she happened by chance to come on a portion of the land of Booz, of the kindred of Elimelech.
    "2:3": [
        "And she went;",
        "and came and gleaned in the field behind the reapers;",
        "and she happened by chance to come on a portion of the land of Booz, of the kindred of Elimelech.",
    ],

    # 2:4 — 3 Greek lines
    # Line1: Καὶ ἰδοὺ Βοὸζ ἦλθεν ἐκ Βαιθλεὲμ = And, behold, Booz came from Bethleem,
    # Line2: καὶ εἶπεν τοῖς θερίζουσιν κύριος μεθ᾿ ὑμῶν· = and said to the reapers, The Lord be with you:
    # Line3: καὶ εἶπον αὐτῷ, εὐλογήσαι σὲ κύριος. = and they said to him, The Lord bless thee.
    "2:4": [
        "And, behold, Booz came from Bethleem,",
        "and said to the reapers, The Lord be with you:",
        "and they said to him, The Lord bless thee.",
    ],

    # 2:5 — 1 Greek line
    "2:5": [
        "And Booz said to his servant who was set over the reapers, Whose is this damsel?",
    ],

    # 2:6 — 2 Greek lines
    # Line1: καὶ ἀπεκρίθη τὸ παιδάριον τὸ ἐφεστὸς ἐπὶ τοὺς θερίζοντας
    #   = And his servant who was set over the reapers answered and said,
    # Line2: καὶ εἶπεν, ἡ παῖς ἡ Μωαβῖτὶς ἐστιν ἡ ἀποστραφεῖσα μετὰ Νωεμὶν ἐξ ἀγροῦ Μωὰβ
    #   = It is the Moabitish damsel who returned with Noemin out of the land of Moab.
    "2:6": [
        "And his servant who was set over the reapers answered and said,",
        "It is the Moabitish damsel who returned with Noemin out of the land of Moab.",
    ],

    # 2:7 — 4 Greek lines
    # Line1: καὶ εἶπεν, συλλέξω δὴ καὶ συνάξω ἐν τοῖς δράγμασιν ὄπισθεν τῶν θεριζόντων·
    #   = And she said, I pray you, let me glean and gather among the sheaves after the reapers:
    # Line2: καὶ ἦλθεν = and she came
    # Line3: καὶ ἔστη ἀπὸ πρωίθεν καὶ ἕως ἑσπέρας, = and stood from morning till evening,
    # Line4: οὐ κατέπαυσεν ἐν τῷ ἀγρῷ μικρόν. = and rested not even a little in the field.
    "2:7": [
        "And she said, I pray you, let me glean and gather among the sheaves after the reapers:",
        "and she came",
        "and stood from morning till evening,",
        "and rested not even a little in the field.",
    ],

    # 2:8 — 4 Greek lines
    # Line1: Καὶ εἶπεν Βοὸζ πρὸς Ῥούθ, οὐκ ἤκουσας, θύγατερ;
    #   = And Booz said to Ruth, Hast thou not heard, my daughter?
    # Line2: μὴ πορευθῇς ἐν ἀγρῷ συλλέξαι ἑτέρῳ,
    #   = go not to glean in another field;
    # Line3: καὶ σὺ οὐ πορεύσῃ ἐντεῦθεν·
    #   = and depart not thou hence,
    # Line4: ὧδε κολλήθητι μετὰ τῶν κορασίων μου·
    #   = join thyself here with my damsels.
    "2:8": [
        "And Booz said to Ruth, Hast thou not heard, my daughter?",
        "go not to glean in another field;",
        "and depart not thou hence,",
        "join thyself here with my damsels.",
    ],

    # 2:9 — 8 Greek lines
    # Line1: οἱ ὀφθαλμοί σου εἰς τὸν ἀγρόν, = Let thine eyes be on the field
    # Line2: οὗ ἐὰν θερίζωσιν, = where my men shall reap,
    # Line3: καὶ πορεύσῃ κατόπισθεν αὐτῶν· = and thou shalt go after them:
    # Line4: ἰδοὺ ἐνετειλάμην τοῖς παιδαρίοις τοῦ μὴ ἅψασθαί σου· = behold, I have charged the young men not to touch thee:
    # Line5: καὶ ὅ τι διψήσεις, = and when thou shalt thirst,
    # Line6: καὶ πορευθήσῃ εἰς τὰ σκεύη = then thou shalt go to the vessels,
    # Line7: καὶ πίεσαι = and drink
    # Line8: ὅθεν ἄν ὑδρεύωνται τὰ παιδάρια. = of that which the young men shall have drawn.
    "2:9": [
        "Let thine eyes be on the field",
        "where my men shall reap,",
        "and thou shalt go after them:",
        "behold, I have charged the young men not to touch thee:",
        "and when thou shalt thirst,",
        "then thou shalt go to the vessels,",
        "and drink",
        "of that which the young men shall have drawn.",
    ],

    # 2:10 — 4 Greek lines
    # Line1: καὶ ἔπεσεν ἐπὶ πρόσωπον αὐτῆς = And she fell upon her face,
    # Line2: καὶ προσεκύνησεν ἐπὶ τὴν γῆν = and did reverence to the ground,
    # Line3: καὶ εἶπεν πρὸς αὐτόν, τί ὅτι εὗρον χάριν ἐν ὀφθαλμοῖς σου τοῦ ἐπιγνῶναί με;
    #   = and said to him, How is it that I have found grace in thine eyes, that thou shouldest take notice of me,
    # Line4: καὶ ἐγώ εἰμι ξένη. = whereas I am a stranger?
    "2:10": [
        "And she fell upon her face,",
        "and did reverence to the ground,",
        "and said to him, How is it that I have found grace in thine eyes, that thou shouldest take notice of me,",
        "whereas I am a stranger?",
    ],

    # 2:11 — 2 Greek lines
    # Line1: Καὶ ἀπεκρίθη Βοὸζ = And Booz answered
    # Line2: καὶ εἶπεν αὐτῇ, ἀπαγγελίᾳ... τρίτης·
    #   = and said to her, It has fully been told me how thou hast dealt with thy mother-in-law after the death of thy husband; and how thou didst leave thy father and thy mother, and the land of thy birth, and camest to a people whom thou knewest not before.
    "2:11": [
        "And Booz answered",
        "and said to her, It has fully been told me how thou hast dealt with thy mother-in-law after the death of thy husband; and how thou didst leave thy father and thy mother, and the land of thy birth, and camest to a people whom thou knewest not before.",
    ],

    # 2:12 — 3 Greek lines
    # Line1: ἀποτείσαι κύριος τὴν ἐργασίαν σου, = The Lord recompense thy work:
    # Line2: καὶ γένοιτο ὁ μισθός σου πλήρης παρὰ κυρίου θεοῦ Ἰσραήλ,
    #   = may a full reward be given thee of the Lord God of Israel,
    # Line3: πρὸς ὃν ἦλθες πεποιθέναι ὑπὸ τὰς πτέρυγας αὐτοῦ.
    #   = to whom thou hast come to trust under his wings.
    "2:12": [
        "The Lord recompense thy work:",
        "may a full reward be given thee of the Lord God of Israel,",
        "to whom thou hast come to trust under his wings.",
    ],

    # 2:13 — 4 Greek lines
    # Line1: ἡ δὲ εἶπεν, εὕροιμι χάριν ἐν ὀφθαλμοῖς σου, κύριε,
    #   = And she said, Let me find grace in thy sight, my lord,
    # Line2: ὅτι παρεκάλεσάς με = because thou hast comforted me,
    # Line3: καὶ ὅτι ἐλάλησας ἐπὶ καρδίαν τῆς δούλης σου,
    #   = and because thou hast spoken kindly to thy handmaid,
    # Line4: καὶ ἰδοὺ ἐγὼ ἔσομαι ὡς μία τῶν παιδισκῶν σου.
    #   = and behold, I shall be as one of thy servants.
    "2:13": [
        "And she said, Let me find grace in thy sight, my lord,",
        "because thou hast comforted me,",
        "and because thou hast spoken kindly to thy handmaid,",
        "and behold, I shall be as one of thy servants.",
    ],

    # 2:14 — 9 Greek lines
    # Line1: Καὶ εἶπεν αὐτῇ Βοόζ, ἤδη ὥρᾳ τοῦ φαγεῖν
    #   = And Booz said to her, Now it is time to eat;
    # Line2: πρόσελθε ὧδε = come hither,
    # Line3: καὶ φάγεσαι τῶν ἄρτων = and thou shalt eat of the bread,
    # Line4: καὶ βάψεις τὸν ψωμόν σου ἐν τῷ ὄξει.
    #   = and thou shalt dip thy morsel in the vinegar:
    # Line5: καὶ ἐκάθισεν Ῥοὺθ ἐκ πλαγίων τῶν θεριζόντων,
    #   = and Ruth sat by the side of the reapers,
    # Line6: καὶ ἐβούνισεν αὐτῇ Βοὸζ ἄλφιτον, = and Booz handed her meal,
    # Line7: καὶ ἔφαγεν = and she ate,
    # Line8: καὶ ἐνεπλήσθη = and was satisfied,
    # Line9: καὶ κατέλιπεν. = and left.
    "2:14": [
        "And Booz said to her, Now it is time to eat;",
        "come hither,",
        "and thou shalt eat of the bread,",
        "and thou shalt dip thy morsel in the vinegar:",
        "and Ruth sat by the side of the reapers,",
        "and Booz handed her meal,",
        "and she ate,",
        "and was satisfied,",
        "and left.",
    ],

    # 2:15 — 3 Greek lines
    # Line1: Καὶ ἀνέστη τοῦ συλλέγειν, = And she rose up to glean;
    # Line2: καὶ ἐνετείλατο Βοὸζ τοῖς παιδαρίοις αὐτοῦ λέγων, καὶ γε ἀνὰ μέσον τῶν δραγμάτων συλλεγέτω,
    #   = and Booz charged his young men, saying, Let her even glean among the sheaves,
    # Line3: καὶ μὴ καταισχύνητε αὐτήν· = and reproach her not.
    "2:15": [
        "And she rose up to glean;",
        "and Booz charged his young men, saying, Let her even glean among the sheaves,",
        "and reproach her not.",
    ],

    # 2:16 — 5 Greek lines
    # Line1: καὶ βαστάζοντες βαστάξατε αὐτῇ = And do ye by all means carry it for her,
    # Line2: καὶ γε παραβάλλοντες παραβαλεῖτε αὐτῇ ἐκ τῶν βεβουνισμένων,
    #   = and ye shall surely let fall for her some of that which is heaped up;
    # Line3: καὶ ἄφετε = and let her eat,
    #   NOTE: ἄφετε = "leave/let" — Brenton renders this as "and let her eat" but the eating is αὐτῇ context
    #   Actually: ἄφετε = let go/leave her to it; "and let her eat" is line3, "and glean" is line4
    #   Wait - let me re-examine: ἄφετε = "and let [it be]" or part of compound expression
    #   Brenton: "and let her eat, and glean, and rebuke her not."
    #   Greek lines: ἄφετε / συλλέξει / οὐκ ἐπιτιμήσετε αὐτῇ.
    #   ἄφετε = "and leave [it]" -> "and let her [eat]"? But Brenton says "let her eat" - hard to split further
    #   καὶ συλλέξει = and glean
    #   καὶ οὐκ ἐπιτιμήσετε αὐτῇ = and rebuke her not.
    # Granularity issue: Brenton "and let her eat" may merge ἄφετε differently
    # Let me map: ἄφετε -> "and let her eat," ; συλλέξει -> "and glean," ; οὐκ ἐπιτιμήσετε -> "and rebuke her not."
    "2:16": [
        "And do ye by all means carry it for her,",
        "and ye shall surely let fall for her some of that which is heaped up;",
        "and let her eat,",
        "and glean,",
        "and rebuke her not.",
    ],

    # 2:17 — 3 Greek lines
    # Line1: καὶ συνέλεξεν ἐν τῷ ἀγρῷ ἕως ἑσπέρας· = So she gleaned in the field till evening,
    # Line2: καὶ ἐρράβδισεν ἃ συνέλεξεν, = and beat out that she had gleaned,
    # Line3: καὶ ἐγενήθη ὡς οἰφὶ κριθῶν. = and it was about an ephah of barley.
    "2:17": [
        "So she gleaned in the field till evening,",
        "and beat out that she had gleaned,",
        "and it was about an ephah of barley.",
    ],

    # 2:18 — 5 Greek lines
    # Line1: Καὶ ἦρεν = And she took it up,
    # Line2: καὶ εἰσῆλθεν εἰς τὴν πόλιν, = and went into the city:
    # Line3: καὶ εἶδεν ἡ πενθερὰ αὐτῆς ἃ συνέλεξεν, = and her mother-in-law saw what she had gleaned,
    # Line4: καὶ ἐξενέγκασα Ῥοὺθ ἔδωκεν αὐτῇ ἃ κατέλιπεν ἐξ ὧν
    #   = and Ruth brought forth and gave to her the food which she had left from what
    # Line5: ἐνεπλήσθη. = she had been satisfied with.
    "2:18": [
        "And she took it up,",
        "and went into the city:",
        "and her mother-in-law saw what she had gleaned,",
        "and Ruth brought forth and gave to her the food which she had left from what",
        "she had been satisfied with.",
    ],

    # 2:19 — 6 Greek lines
    # Line1: καὶ εἶπεν αὐτῇ ἡ πενθερὰ αὐτῆς, ποῦ συνέλεξας σήμερον καὶ ποῦ ἐποίησας;
    #   = And her mother-in-law said to her, Where hast thou gleaned to-day, and where hast thou wrought?
    # Line2: εἴη ὁ ἐπιγνούς σὲ εὐλογημένος. = blessed be he that took notice of thee.
    # Line3: καὶ ἀπήγγειλεν Ῥοὺθ τῇ πενθερᾷ αὐτῆς ποῦ ἐποίησεν,
    #   = And Ruth told her mother-in-law where she had wrought,
    # Line4: καὶ εἶπεν, τὸ ὄνομα τοῦ ἀνδρός, = and said, The name of the man
    # Line5: μεθ᾿ οὗ ἐποίησα σήμερον, = with whom I wrought to-day
    # Line6: Βοόζ. = is Booz.
    "2:19": [
        "And her mother-in-law said to her, Where hast thou gleaned to-day, and where hast thou wrought?",
        "blessed be he that took notice of thee.",
        "And Ruth told her mother-in-law where she had wrought,",
        "and said, The name of the man",
        "with whom I wrought to-day",
        "is Booz.",
    ],

    # 2:20 — 4 Greek lines
    # Line1: καὶ εἶπεν Νωεμὶν τῇ νύμφῃ αὐτῆς, εὐλογητός ἐστιν τῷ κυρίῳ,
    #   = And Noemin said to her daughter-in-law, Blessed is he of the Lord,
    # Line2: ὅτι οὐκ ἐγκατέλιπεν τὸ ἔλεος αὐτοῦ μετὰ τῶν ζώντων καὶ μετὰ τῶν τεθνηκότων.
    #   = because he has not failed in his mercy with the living and with the dead:
    # Line3: καὶ εἶπεν αὐτῇ Νωεμίν, ἐγγίζει ἡμῖν ὁ ἀνήρ,
    #   = and Noemin said to her, The man is near akin to us,
    # Line4: ἐκ τῶν ἀγχιστευόντων ἡμᾶς ἐστιν. = he is one of our relations.
    "2:20": [
        "And Noemin said to her daughter-in-law, Blessed is he of the Lord,",
        "because he has not failed in his mercy with the living and with the dead:",
        "and Noemin said to her, The man is near akin to us,",
        "he is one of our relations.",
    ],

    # 2:21 — 2 Greek lines
    # Line1: καὶ εἶπεν Ῥοὺθ πρὸς τὴν πενθερὰν αὐτῆς, καὶ γε ὅτι εἶπεν πρός με μετὰ τῶν παιδαρίων μου προσκολλήθητι,
    #   = And Ruth said to her mother-in-law, Yea, he said also to me, Keep close to my damsels,
    # Line2: ἕως ἄν τελέσωσιν ὅλον τὸν ἀμητόν, ὃς ὑπάρχει μοι.
    #   = until the men shall have finished all my reaping.
    "2:21": [
        "And Ruth said to her mother-in-law, Yea, he said also to me, Keep close to my damsels,",
        "until the men shall have finished all my reaping.",
    ],

    # 2:22 — 1 Greek line, whole verse
    "2:22": [
        "And Noemin said to Ruth her daughter-in-law, It is well, daughter, that thou wentest out with his damsels; thus they shall not meet thee in another field.",
    ],

    # 2:23 — 3 Greek lines
    # Line1: καὶ προσεκολλήθη Ῥοὺθ τοῖς κορασίοις Βοὸζ συλλέγειν
    #   = And Ruth joined herself to the damsels of Booz to glean
    # Line2: ἕως οὗ συνετέλεσεν τὸν θερισμὸν τῶν κριθῶν καὶ τῶν πυρῶν.
    #   = until they had finished the barley-harvest and the wheat-harvest.
    # Line3: καὶ ἐκάθισεν μετὰ τῆς πενθερᾶς αὐτῆς.
    #   = (no distinct English — Brenton omits this clause, or merges it above)
    #   NOTE: Brenton does NOT include "and she dwelt with her mother-in-law" separately
    #   The full Brenton text: "And Ruth joined herself to the damsels of Booz to glean until they had finished the barley-harvest and the wheat-harvest."
    #   The Greek has 3 lines but Brenton only renders 2 clauses. Line3 gets "".
    "2:23": [
        "And Ruth joined herself to the damsels of Booz to glean",
        "until they had finished the barley-harvest and the wheat-harvest.",
        "",
    ],
}

# Now verify token-exact for each verse
token_fail = []
granularity_flag = []
verse_order = ["2:1","2:2","2:3","2:4","2:5","2:6","2:7","2:8","2:9","2:10",
               "2:11","2:12","2:13","2:14","2:15","2:16","2:17","2:18","2:19","2:20",
               "2:21","2:22","2:23"]

print("=== TOKEN-EXACT VERIFICATION ===")
all_pass = True
for ref in verse_order:
    original = verses_brenton[ref]
    spans = proposed_alignments[ref]
    concat = "".join(spans)
    orig_norm = normalize(original)
    concat_norm = normalize(concat)
    status = "PASS" if orig_norm == concat_norm else "FAIL"
    if status == "FAIL":
        token_fail.append(ref)
        all_pass = False
        print(f"{ref}: FAIL")
        print(f"  original_norm: {orig_norm[:80]}...")
        print(f"  concat_norm:   {concat_norm[:80]}...")
    else:
        print(f"{ref}: PASS ({len(spans)} spans)")

# Check 2:23 granularity flag (line 3 is empty - Brenton coarser)
print("\n=== GRANULARITY FLAGS ===")
print("2:23: line 3 empty (Brenton omits 'and she dwelt with her mother-in-law')")
granularity_flag = ["2:23"]
# Also check if 2:6 line1/line2 split is questionable
# The Greek splits: "answered" vs "said, [content]" - Brenton collapses to "answered and said,"
# That's actually fine - we split at "and said,"

print(f"\ntoken_fail: {token_fail}")
print(f"granularity_flag: {granularity_flag}")
