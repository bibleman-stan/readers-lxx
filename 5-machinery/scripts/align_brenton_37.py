import re
import sys
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def normalize(text):
    return re.sub(r'[^a-z0-9]', '', text.lower())

def check_token_exact(spans, original):
    return normalize(''.join(spans)) == normalize(original)

grk_atm = {
    '37:1': [
        'kateikei de Iakob en te ge,',
        'hou pareikesen ho pater autou,',
        'en ge Chanaan.',
    ],
    '37:2': [
        'hautai de hai geneseis Iakob',
        'Ioseph deka hepta eton en poimainon meta ton adelphon autou',
        'katenegken de Ioseph psogon poneron pros Israel ton patera auton.',
    ],
    '37:3': [
        'Iakob de egapa ton Ioseph para pantas tous huious autou',
        'epoiesen de auto chitona poikilon.',
    ],
    '37:4': [
        'idontes de hoi adelphoi autou hoti auton ho pater philei ek panton ton huion autou emisesan auton',
        'kai ouk edunanto lalein auto ouden eirenikron.',
    ],
    '37:5': [
        'Enupniastheis de Ioseph enupnion apengeilen auto tois adelphois autou',
    ],
    '37:6': [
        'kai eipen autois Akousate tou enupniou toutou hou enupniasthen',
    ],
    '37:7': [
        'omeen hemas desmeuein dragmata en meso to pedio',
        'kai aneste to emon dragma',
        'kai orthothee',
        'peristraphenta de ta dragmata humon prosekuensan to emon dragma.',
    ],
    '37:8': [
        'eipan de auto hoi adelphoi Me basileuon basileuseis eph hemas e kurieuon kurieuoseis hemon',
        'kai prosethento eti misein auton heneken ton enupnion autou kai heneken ton hematon autou.',
    ],
    '37:9': [
        'eiden de enupnion heteron',
        'kai diegasato auto to patri autou kai tois adelphois autou',
        'kai eipen Idou enupniasamen enupnion heteron',
        'hosper ho helios kai he selene kai hendeka asteres prosekuenoun me.',
    ],
    '37:10': [
        'kai epetimesen auto ho pater autou',
        'kai eipen auto Ti to enupnion touto ho enupniasthes',
        'ara ge elthontes eleusometha ego te kai he meter sou kai hoi adelphoi sou',
        'proskunesai soi epi ten gen',
    ],
    '37:11': [
        'ezeloson de auton hoi adelphoi autou',
        'ho de pater autou dietereesen to hema.',
    ],
    '37:12': [
        'Eporeuthesan de hoi adelphoi autou boskein ta probata tou patros auton eis Suchem.',
    ],
    '37:13': [
        'kai eipen Israel pros Ioseph Ouch hoi adelphoi sou poimainousin en Suchem',
        'deuro',
        'aposteiolo se pros autous.',
        'eipen de auto Idou ego',
    ],
    '37:14': [
        'eipen de auto Israel Poreutheis',
        'ide ei hugiainousin hoi adelphoi sou kai ta probata',
        'kai anangeilor moi.',
        'kai apesteilen auton ek tes koilados tes Chebron',
        'kai elthen eis Suchem.',
    ],
    '37:15': [
        'kai heuren auton anthropos planomenon en to pedio',
        'erotesen de auton ho anthropos legon Ti zeteis',
    ],
    '37:16': [
        'ho de eipen Tous adelphous mou zeto',
        'anangeilor moi pou boskousin.',
    ],
    '37:17': [
        'eipen de auto ho anthropos Aperekasan enteuten',
        'ekousa gar auton legonton Poreuthomen eis Dothaim',
        'kai eporeuthe Ioseph katopisthen ton adelphon autou',
        'kai heuren autous en Dothaim',
    ],
    '37:18': [
        'proeison de auton makrothen',
        'pro tou engesai auton pros autous',
        'kai eponereuonto',
        'tou apokteinai auton.',
    ],
    '37:19': [
        'eipan de',
        'hekastos pros ton adelphon autou',
        'Idou ho enupniastes ekeinos erchetai',
    ],
    '37:20': [
        'nun oun deute',
        'apokteinomen auton',
        'kai rhipsomen auton eis hena ton lakkon',
        'kai eroumen Therion poneron katephagen auton',
        'kai opsometha ti estai ta enupnia autou.',
    ],
    '37:21': [
        'akousas de Rhouben exeilato auton ek ton cheiron auton',
        'kai eipen Ou pataxomen auton eis psuchen.',
    ],
    '37:22': [
        'eipen de autois Rhouben Me ekchete haima',
        'embalete auton eis ton lakkon touton ton en te eremo',
        'cheira de me epenenkete auto',
        'hopos exeleta auton ek ton cheiron auton',
        'kai apodo auton to patri autou.',
    ],
    '37:23': [
        'egeneto de',
        'heenika elthen Ioseph pros tous adelphous autou',
        'exedusan ton Ioseph ton chitona ton poikilon ton peri auton',
    ],
    '37:24': [
        'kai labontes auton errhipsan eis ton lakkon',
        'ho de lakkos kenos',
        'hudor ouk eichen.',
    ],
    '37:25': [
        'Ekathisan de phagein arton',
        'kai anablepsantes tois ophthalmois eidon',
        'kai idou hodoiporoi Ismaelitai erchonto ek Galaad',
        'kai hai kamelos auton egemon thumamaton kai rhetines kai staktes',
        'eporeuonto de katagagein eis Aigupton.',
    ],
    '37:26': [
        'eipen de Ioudas pros tous adelphous autou Ti chresmon',
        'ean apokteinomen ton adelphon hemon',
        'kai krupsomen to haima autou',
    ],
    '37:27': [
        'deute',
        'apodometha auton tois Ismaelitais toutois',
        'hai de cheires hemon me estosan ep auton hoti adelphos hemon kai sarx hemon estin.',
        'ekousan de hoi adelphoi autou.',
    ],
    '37:28': [
        'kai paraporeuonto hoi anthropoi hoi Madienaioi hoi emporoi',
        'kai exeilkusan',
        'kai anebibasan ton Ioseph ek tou lakkou',
        'kai apedonto ton Ioseph tois Ismaelitais eikosi chruseon',
        'kai katagagon ton Ioseph eis Aigupton.',
    ],
    '37:29': [
        'anestrepsen de Rhouben epi ton lakkon',
        'kai ouch hora ton Ioseph en to lakko',
        'kai dierrhexen ta himatia autou.',
    ],
    '37:30': [
        'kai anestrepsen pros tous adelphous autou',
        'kai eipen To paidarion ouk estin',
        'ego de pou poreuomai eti',
    ],
    '37:31': [
        'Labontes de ton chitona tou Ioseph osphaxan eriphon aigon',
        'kai emolynan ton chitona to haimati.',
    ],
    '37:32': [
        'kai apesteilan ton chitona ton poikilon',
        'kai eisenegkan to patri auton',
        'kai eipan Touton heuromen',
        'epignothi ei chiton tou huiou sou estin e ou.',
    ],
    '37:33': [
        'kai epegno auton',
        'kai eipen Chiton tou huiou mou estin',
        'therion poneron katephagen auton',
        'therion herpase ton Ioseph.',
    ],
    '37:34': [
        'dierrhexen de Iakob ta himatia autou',
        'kai epetheto sakkon epi ten osphin autou',
        'kai epethei ton huion autou hemeras pollas.',
    ],
    '37:35': [
        'sunechthesan de pantes hoi huioi autou kai hai thugateres',
        'kai elthon',
        'parakalesai auton',
        'kai ouk eethelen parakaleisthai',
        'legon hoti Katabesomai pros ton huion mou penthon eis hadou.',
        'kai eklausen auton ho pater autou.',
    ],
    '37:36': [
        'hoi de Madienaioi apedonto ton Ioseph eis Aigupton to Petephre to spadonti Pharao archimageiero.',
    ],
}

# Full Brenton text per verse
brenton = {
    '37:1': 'And Jacob dwelt in the land where his father sojourned, in the land of Chanaan.',
    '37:2': 'And these are the generations of Jacob. And Joseph was seventeen years old, feeding the sheep of his father with his brethren, being young; with the sons of Balla, and with the sons of Zelpha, the wives of his father; and Joseph brought to Israel their father their evil reproach.',
    '37:3': 'And Jacob loved Joseph more than all his sons, because he was to him the son of old age; and he made for him a coat of many colours.',
    '37:4': 'And his brethren having seen that his father loved him more than all his sons, hated him, and could not speak anything peaceable to him.',
    '37:5': 'And Joseph dreamed a dream, and reported it to his brethren.',
    '37:6': 'And he said to them, Hear this dream which I have dreamed.',
    '37:7': 'I thought ye were binding sheaves in the middle of the field, and my sheaf stood up and was erected, and your sheaves turned round, and did obeisance to my sheaf.',
    '37:8': 'And his brethren said to him, Shalt thou indeed reign over us, or shalt thou indeed be lord over us? And they hated him still more for his dreams and for his words.',
    '37:9': 'And he dreamed another dream, and related it to his father, and to his brethren, and said, Behold, I have dreamed another dream: as it were the sun, and the moon, and the eleven stars did me reverence.',
    '37:10': 'And his father rebuked him, and said to him, What is this dream which thou hast dreamed? shall indeed both I and thy mother and thy brethren come and bow before thee to the earth?',
    '37:11': 'And his brethren envied him; but his father observed the saying.',
    '37:12': 'And his brethren went to feed the sheep of their father to Sychem.',
    '37:13': 'And Israel said to Joseph, Do not thy brethren feed their flock in Sychem? Come, I will send thee to them; and he said to him, Behold, I am here.',
    '37:14': 'And Israel said to him, Go and see if thy brethren and the sheep are well, and bring me word; and he sent him out of the valley of Chebron, and he came to Sychem.',
    '37:15': 'And a man found him wandering in the field; and the man asked him, saying, What seekest thou?',
    '37:16': 'And he said, I am seeking my brethren; tell me where they feed their flocks.',
    '37:17': 'And the man said to him, They have departed hence, for I heard them saying, Let us go to Dothaim; and Joseph went after his brethren, and found them in Dothaim.',
    '37:18': 'And they spied him from a distance before he drew nigh to them, and they wickedly took counsel to slay him.',
    '37:19': 'And each said to his brother, Behold, that dreamer comes.',
    '37:20': 'Now then come, let us kill him, and cast him into one of the pits; and we will say, An evil wild beast has devoured him; and we shall see what his dreams will be.',
    '37:21': 'And Ruben having heard it, rescued him out of their hands, and said, Let us not kill him.',
    '37:22': 'And Ruben said to them, Shed not blood; cast him into one of these pits in the wilderness, but do not lay your hand upon him; that he might rescue him out of their hands, and restore him to his father.',
    '37:23': 'And it came to pass, when Joseph came to his brethren, that they stripped Joseph of his many-coloured coat that was upon him.',
    '37:24': 'And they took him and cast him into the pit; and the pit was empty, it had not water.',
    '37:25': 'And they sat down to eat bread; and having lifted up their eyes they beheld, and lo, Ismaelitish travellers came from Galaad, and their camels were heavily loaded with spices, and resin, and myrrh; and they went to bring them to Egypt.',
    '37:26': 'And Judas said to his brethren, What profit is it if we slay our brother, and conceal his blood?',
    '37:27': 'Come, let us sell him to these Ismaelites, but let not our hands be upon him, because he is our brother and our flesh; and his brethren hearkened.',
    '37:28': 'And the men, the merchants of Madian, went by, and they drew and lifted Joseph out of the pit, and sold Joseph to the Ismaelites for twenty pieces of gold; and they brought Joseph down into Egypt.',
    '37:29': 'And Ruben returned to the pit, and sees not Joseph in the pit; and he rent his garments.',
    '37:30': 'And he returned to his brethren and said, The boy is not; and I, whither am I yet to go?',
    '37:31': 'And having taken the coat of Joseph, they slew a kid of the goats, and stained the coat with the blood.',
    '37:32': "And they sent the coat of many colours; and they brought it to their father, and said, This have we found; know if it be thy son's coat or no.",
    '37:33': "And he recognised it, and said, It is my son's coat, an evil wild beast has devoured him; a wild beast has carried off Joseph.",
    '37:34': 'And Jacob rent his clothes, and put sackcloth on his loins, and mourned for his son many days.',
    '37:35': 'And all his sons and his daughters gathered themselves together, and came to comfort him; but he would not be comforted, saying, I will go down to my son mourning to Hades; and his father wept for him.',
    '37:36': 'And the Madianites sold Joseph into Egypt; to Petephres, the eunuch of Pharao, captain of the guard.',
}

# Manual alignment: for each verse, list of Brenton spans matching Greek ATU lines
alignment = {
    '37:1': [
        'And Jacob dwelt in the land where his father sojourned,',
        '',
        'in the land of Chanaan.',
    ],
    '37:2': [
        'And these are the generations of Jacob.',
        'And Joseph was seventeen years old, feeding the sheep of his father with his brethren, being young; with the sons of Balla, and with the sons of Zelpha, the wives of his father;',
        'and Joseph brought to Israel their father their evil reproach.',
    ],
    '37:3': [
        'And Jacob loved Joseph more than all his sons, because he was to him the son of old age;',
        'and he made for him a coat of many colours.',
    ],
    '37:4': [
        'And his brethren having seen that his father loved him more than all his sons, hated him,',
        'and could not speak anything peaceable to him.',
    ],
    '37:5': [
        'And Joseph dreamed a dream, and reported it to his brethren.',
    ],
    '37:6': [
        'And he said to them, Hear this dream which I have dreamed.',
    ],
    '37:7': [
        'I thought ye were binding sheaves in the middle of the field,',
        'and my sheaf stood up',
        'and was erected,',
        'and your sheaves turned round, and did obeisance to my sheaf.',
    ],
    '37:8': [
        'And his brethren said to him, Shalt thou indeed reign over us, or shalt thou indeed be lord over us?',
        'And they hated him still more for his dreams and for his words.',
    ],
    '37:9': [
        'And he dreamed another dream,',
        'and related it to his father, and to his brethren,',
        'and said, Behold, I have dreamed another dream:',
        'as it were the sun, and the moon, and the eleven stars did me reverence.',
    ],
    '37:10': [
        'And his father rebuked him,',
        'and said to him, What is this dream which thou hast dreamed?',
        'shall indeed both I and thy mother and thy brethren come',
        'and bow before thee to the earth?',
    ],
    '37:11': [
        'And his brethren envied him;',
        'but his father observed the saying.',
    ],
    '37:12': [
        'And his brethren went to feed the sheep of their father to Sychem.',
    ],
    '37:13': [
        'And Israel said to Joseph, Do not thy brethren feed their flock in Sychem?',
        'Come,',
        'I will send thee to them;',
        'and he said to him, Behold, I am here.',
    ],
    '37:14': [
        'And Israel said to him, Go',
        'and see if thy brethren and the sheep are well,',
        'and bring me word;',
        'and he sent him out of the valley of Chebron,',
        'and he came to Sychem.',
    ],
    '37:15': [
        'And a man found him wandering in the field;',
        'and the man asked him, saying, What seekest thou?',
    ],
    '37:16': [
        'And he said, I am seeking my brethren;',
        'tell me where they feed their flocks.',
    ],
    '37:17': [
        'And the man said to him, They have departed hence,',
        'for I heard them saying, Let us go to Dothaim;',
        'and Joseph went after his brethren,',
        'and found them in Dothaim.',
    ],
    '37:18': [
        'And they spied him from a distance',
        'before he drew nigh to them,',
        'and they wickedly took counsel',
        'to slay him.',
    ],
    '37:19': [
        'And each said',
        'to his brother,',
        'Behold, that dreamer comes.',
    ],
    '37:20': [
        'Now then come,',
        'let us kill him,',
        'and cast him into one of the pits;',
        'and we will say, An evil wild beast has devoured him;',
        'and we shall see what his dreams will be.',
    ],
    '37:21': [
        'And Ruben having heard it, rescued him out of their hands,',
        'and said, Let us not kill him.',
    ],
    '37:22': [
        'And Ruben said to them, Shed not blood;',
        'cast him into one of these pits in the wilderness,',
        'but do not lay your hand upon him;',
        'that he might rescue him out of their hands,',
        'and restore him to his father.',
    ],
    '37:23': [
        'And it came to pass,',
        'when Joseph came to his brethren,',
        'that they stripped Joseph of his many-coloured coat that was upon him.',
    ],
    '37:24': [
        'And they took him and cast him into the pit;',
        'and the pit was empty,',
        'it had not water.',
    ],
    '37:25': [
        'And they sat down to eat bread;',
        'and having lifted up their eyes they beheld,',
        'and lo, Ismaelitish travellers came from Galaad,',
        'and their camels were heavily loaded with spices, and resin, and myrrh;',
        'and they went to bring them to Egypt.',
    ],
    '37:26': [
        'And Judas said to his brethren, What profit is it',
        'if we slay our brother,',
        'and conceal his blood?',
    ],
    '37:27': [
        'Come,',
        'let us sell him to these Ismaelites,',
        'but let not our hands be upon him, because he is our brother and our flesh;',
        'and his brethren hearkened.',
    ],
    '37:28': [
        'And the men, the merchants of Madian, went by,',
        'and they drew',
        'and lifted Joseph out of the pit,',
        'and sold Joseph to the Ismaelites for twenty pieces of gold;',
        'and they brought Joseph down into Egypt.',
    ],
    '37:29': [
        'And Ruben returned to the pit,',
        'and sees not Joseph in the pit;',
        'and he rent his garments.',
    ],
    '37:30': [
        'And he returned to his brethren',
        'and said, The boy is not;',
        'and I, whither am I yet to go?',
    ],
    '37:31': [
        'And having taken the coat of Joseph, they slew a kid of the goats,',
        'and stained the coat with the blood.',
    ],
    '37:32': [
        'And they sent the coat of many colours;',
        'and they brought it to their father,',
        'and said, This have we found;',
        "know if it be thy son's coat or no.",
    ],
    '37:33': [
        'And he recognised it,',
        "and said, It is my son's coat,",
        'an evil wild beast has devoured him;',
        'a wild beast has carried off Joseph.',
    ],
    '37:34': [
        'And Jacob rent his clothes,',
        'and put sackcloth on his loins,',
        'and mourned for his son many days.',
    ],
    '37:35': [
        'And all his sons and his daughters gathered themselves together,',
        'and came',
        'to comfort him;',
        'but he would not be comforted,',
        'saying, I will go down to my son mourning to Hades;',
        'and his father wept for him.',
    ],
    '37:36': [
        'And the Madianites sold Joseph into Egypt; to Petephres, the eunuch of Pharao, captain of the guard.',
    ],
}

verse_order = [f'37:{i}' for i in range(1, 37)]
token_fail = []
granularity_flag = []

for ref in verse_order:
    original = brenton[ref]
    spans = alignment[ref]
    n_grk = len(grk_atm[ref])
    n_spans = len(spans)

    if n_spans != n_grk:
        print(f"COUNT MISMATCH {ref}: {n_grk} Greek lines but {n_spans} spans!")

    if not check_token_exact(spans, original):
        print(f"TOKEN FAIL {ref}")
        orig_norm = normalize(original)
        join_norm = normalize(''.join(spans))
        # Find first diff
        for i, (a, b) in enumerate(zip(orig_norm, join_norm)):
            if a != b:
                print(f"  First diff at pos {i}: orig={repr(orig_norm[max(0,i-10):i+20])} join={repr(join_norm[max(0,i-10):i+20])}")
                break
        if len(orig_norm) != len(join_norm):
            print(f"  Length diff: orig={len(orig_norm)} join={len(join_norm)}")
        token_fail.append(ref)
    else:
        print(f"OK {ref}")

    empty_lines = [i for i, s in enumerate(spans) if s == '']
    if empty_lines:
        granularity_flag.append(ref)
        print(f"  GRANULARITY FLAG {ref}: empty spans at indices {empty_lines}")

print(f"\nToken fails: {token_fail}")
print(f"Granularity flags: {granularity_flag}")
