"""
Analyze granularity flag candidates for genesis-10 Brenton alignment.
A granularity_flag verse is one where Brenton is genuinely coarser than the Greek:
multiple Greek ATU lines but Brenton renders them as an undivided unit with no
clean split point.
"""
import sys
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Multi-Greek-line verses and their split assessment
cases = [
    ('10:1', 2,
     'Split at semicolon matching Greek clause boundary. Clean.'),
    ('10:5', 3,
     'Three Greek lines map to three distinct Brenton phrases separated by commas. Clean.'),
    ('10:8', 2,
     'Greek: (1) Chus begot Nebrod, (2) he began to be giant. Brenton: "And Chus begot Nebrod: he began..." - colon marks exact same boundary. Clean.'),
    ('10:9', 2,
     'Greek: (1) was giant hunter, (2) therefore they say. Brenton splits at semicolon. Clean.'),
    ('10:11', 2,
     'Greek: (1) out of that land came Assur, (2) and built Ninevi/Rhooboth/Chalach. Brenton: one sentence joined by comma. Split after "Assur," is clean - same clause break.'),
    ('10:12', 2,
     'Greek: (1) and Dase between Ninevi and Chalach, (2) this is the great city. Brenton split at colon. Clean.'),
    ('10:18', 2,
     'Greek: (1) Aradian/Samarean/Amathite list, (2) and after this the tribes dispersed. Brenton semicolon marks same boundary. Clean.'),
    ('10:21', 2,
     'Greek: (1) and to Sem himself were born, (2) father of all sons of Heber, brother of Japheth. Brenton fuses into one participial sentence. Split at comma before "the father" - clean enough but Brenton somewhat coarser (it is one sentence, the appositive runs continuously). BORDERLINE - flag.'),
    ('10:24', 3,
     'Three parallel begot-clauses. Brenton: "And Arphaxad begot Cainan, and Cainan begot Sala. And Sala begot Heber." - period break combines 1+2. The split "and Cainan begot Sala." (ends with period) is clean at the punctuation. Clean.'),
    ('10:25', 4,
     'Four Greek clauses map cleanly to four comma-delimited Brenton phrases. Clean.'),
    ('10:29', 2,
     'Greek: (1) names list, (2) all these were sons of Jektan. Brenton: one sentence joined by comma. Split clean.'),
    ('10:32', 2,
     'Greek: (1) tribes of Noe by generations/nations, (2) from them islands of Gentiles scattered. Brenton: split at colon. Clean.'),
]

print('Granularity analysis for multi-Greek-line verses:')
for ref, n, note in cases:
    print(f'  {ref} ({n} Greek lines): {note}')

print()
print('Assessment:')
print('  10:21: borderline - Brenton fuses main clause + appositive into one participial sentence.')
print('         The Greek separates "were children born" from the appositive description.')
print('         Brenton: one flowing sentence. Split is defensible but the English is genuinely coarser.')
print()
print('  All other multi-line verses: clean splits found.')
print()
print('granularity_flag candidates: [10:21]')
print()
print('Note: granularity_flag means Brenton is genuinely coarser than the Greek segmentation.')
print('In 10:21 the Greek has two distinct sense-units (predication + appositive) that Brenton')
print('renders as a single participial construction. The split is valid but Brenton loses the')
print('semantic weight of the second Greek line as an independent unit.')
