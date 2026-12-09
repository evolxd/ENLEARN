"""Convert US spellings to Canadian spellings in lesson text.

Only whole words are changed, and the case of the original word is kept
(lower, Capitalized or UPPER). Words that Canadian English spells the same
way as US English (program, tire, check, -ize endings) are left alone.
"""
import re

# US stem -> Canadian stem. Each stem also covers common endings
# (s, ed, ing, er, ers, able, ite, ites, hood ...), see _ENDINGS.
_STEMS = {
    'honor': 'honour', 'color': 'colour', 'favor': 'favour', 'flavor': 'flavour',
    'neighbor': 'neighbour', 'harbor': 'harbour', 'humor': 'humour', 'labor': 'labour',
    'rumor': 'rumour', 'behavior': 'behaviour', 'savior': 'saviour', 'vapor': 'vapour',
    'odor': 'odour', 'armor': 'armour', 'parlor': 'parlour', 'endeavor': 'endeavour',
    'valor': 'valour', 'vigor': 'vigour', 'splendor': 'splendour',
}
# Whole-word replacements (no endings added).
_WORDS = {
    'center': 'centre', 'centers': 'centres', 'centered': 'centred',
    'theater': 'theatre', 'theaters': 'theatres',
    'fiber': 'fibre', 'fibers': 'fibres', 'meter': 'metre', 'meters': 'metres',
    'liter': 'litre', 'liters': 'litres', 'kilometer': 'kilometre', 'kilometers': 'kilometres',
    'centimeter': 'centimetre', 'centimeters': 'centimetres', 'millimeter': 'millimetre',
    'millimeters': 'millimetres', 'sombre': 'sombre', 'somber': 'sombre',
    'gray': 'grey', 'grayer': 'greyer', 'grayish': 'greyish',
    'traveled': 'travelled', 'traveling': 'travelling', 'traveler': 'traveller',
    'travelers': 'travellers', 'canceled': 'cancelled', 'canceling': 'cancelling',
    'labeled': 'labelled', 'labeling': 'labelling', 'modeled': 'modelled',
    'modeling': 'modelling', 'leveled': 'levelled', 'leveling': 'levelling',
    'fueled': 'fuelled', 'fueling': 'fuelling', 'jeweler': 'jeweller',
    'jewelry': 'jewellery', 'marvelous': 'marvellous', 'woolen': 'woollen',
    'practiced': 'practised', 'practicing': 'practising',
    'defense': 'defence', 'offense': 'offence', 'catalog': 'catalogue',
    'catalogs': 'catalogues', 'dialog': 'dialogue', 'mustache': 'moustache',
    'plow': 'plough', 'plows': 'ploughs', 'pajamas': 'pyjamas', 'aluminum': 'aluminium',
}
_ENDINGS = ('', 's', 'ed', 'ing', 'er', 'ers', 'able', 'ably', 'ite', 'ites', 'hood', 'hoods',
            'ful', 'less', 'ous', 'ing', 'ly')

_TABLE = dict(_WORDS)
for us, ca in _STEMS.items():
    for end in _ENDINGS:
        _TABLE.setdefault(us + end, ca + end)
# Latin-derived forms drop the u in Canadian English too.
for keep in ('honorary', 'humorous', 'laborious', 'vaporize', 'odorless'):
    _TABLE.pop(keep, None)
_TABLE['humorous'] = 'humorous'

_RX = re.compile(r"\b(" + "|".join(sorted(map(re.escape, _TABLE), key=len, reverse=True)) + r")\b", re.I)


def _match_case(src, dst):
    if src.isupper() and len(src) > 1:
        return dst.upper()
    if src[0].isupper():
        return dst[0].upper() + dst[1:]
    return dst


def to_canadian(text):
    """Return text with US spellings replaced by Canadian ones."""
    if not text:
        return text
    return _RX.sub(lambda m: _match_case(m.group(0), _TABLE[m.group(0).lower()]), text)


def us_spellings(text):
    """List the US spellings found in text (empty when it is already Canadian)."""
    return [m.group(0) for m in _RX.finditer(text or '') if _TABLE[m.group(0).lower()] != m.group(0).lower()]


def chunks_to_canadian(chunks, old_en, new_en):
    """Rebuild a syllable string such as 'HON·or' for a word whose spelling changed.

    Separators keep their letter positions; extra letters go into the last chunk.
    """
    if old_en.lower() == new_en.lower():
        return chunks
    parts = chunks.split('·')
    out, pos = [], 0
    for i, p in enumerate(parts):
        n = len(p) if i < len(parts) - 1 else len(new_en) - pos
        seg = new_en[pos:pos + n]
        out.append(seg.upper() if p.isupper() else seg.lower())
        pos += n
    return '·'.join(out)
