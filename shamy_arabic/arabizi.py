"""Arabizi (Latin-script chat Arabic) to Arabic script.

Rule based, tuned for Egyptian/Levantine/Gulf chat. It is a baseline: Arabizi is
ambiguous (short vowels are not written), so a small lexicon of very common words
is applied first, then letter rules.
"""
import re

# Digits used as letters
_DIGIT_MAP = {"2": "ء", "3": "ع", "5": "خ", "6": "ط", "7": "ح", "8": "غ", "9": "ق"}
_DIGRAPHS = [  # longest first
    ("sh", "ش"), ("kh", "خ"), ("gh", "غ"), ("th", "ث"), ("dh", "ذ"), ("ch", "تش"),
    ("ee", "ي"), ("oo", "و"), ("aa", "ا"), ("ou", "و"), ("ei", "ي"), ("ai", "ي"), ("ay", "ي"),
    ("3'", "غ"), ("7'", "خ"), ("6'", "ظ"), ("9'", "ض"), ("2'", "ء"),
]
_LETTERS = {
    "b": "ب", "t": "ت", "g": "ج", "j": "ج", "d": "د", "r": "ر", "z": "ز", "s": "س",
    "f": "ف", "q": "ق", "k": "ك", "l": "ل", "m": "م", "n": "ن", "h": "ه", "w": "و",
    "y": "ي", "p": "ب", "v": "ف", "x": "كس", "c": "ك",
}
_VOWELS_INITIAL = {"a": "ا", "e": "ا", "i": "ا", "o": "ا", "u": "ا"}
_VOWELS_FINAL = {"a": "ا", "e": "ه", "i": "ي", "o": "و", "u": "و"}

LEXICON = {
    "ana": "انا", "enta": "انت", "enty": "انتي", "inta": "انت", "inti": "انتي", "ya": "يا",
    "ahlan": "اهلا", "ahla": "اهلا", "marhaba": "مرحبا", "salam": "سلام", "shukran": "شكرا",
    "shokran": "شكرا", "habibi": "حبيبي", "habibti": "حبيبتي", "inshallah": "ان شاء الله",
    "insha2allah": "ان شاء الله", "inshaallah": "ان شاء الله", "mashallah": "ما شاء الله",
    "alhamdulillah": "الحمد لله", "wallah": "والله", "wallahi": "والله", "yalla": "يلا",
    "yala": "يلا", "ezayak": "ازيك", "ezzayak": "ازيك", "ezayek": "ازيك", "kifak": "كيفك",
    "kifek": "كيفك", "shlonak": "شلونك", "shlonek": "شلونك", "eh": "ايه", "ayh": "ايه",
    "leh": "ليه", "ezay": "ازاي", "feen": "فين", "fen": "فين", "emta": "امتى", "ma3lesh": "معلش",
    "maaleesh": "معلش", "la2": "لا", "aywa": "ايوه", "aywa": "ايوه", "tab3an": "طبعا",
    "kteer": "كتير", "kter": "كتير", "awi": "اوي", "awy": "اوي", "awiy": "اوي", "gedan": "جدا", "gdn": "جدا", "ta3a2od": "تعاقد",
    "el": "ال", "fi": "في", "fe": "في", "min": "من", "ma3": "مع", "ala": "على", "3ala": "على",
    "da": "ده", "dah": "ده", "di": "دي", "dy": "دي", "mesh": "مش", "msh": "مش", "bas": "بس",
    "kda": "كده", "keda": "كده", "keda": "كده", "ya3ni": "يعني", "ba2a": "بقى", "baa": "بقى",
    "kitab": "كتاب", "7abibi": "حبيبي", "7abibti": "حبيبتي", "7abeby": "حبيبي", "kebir": "كبير", "kabir": "كبير", "salah": "صلاح", "mohamed": "محمد", "muhammad": "محمد", "ahmed": "احمد", "omar": "عمر", "ali": "علي",
    "allah": "الله", "rabbena": "ربنا", "sah": "صح", "sa7": "صح", "tamam": "تمام",
    "mabrouk": "مبروك", "mabrook": "مبروك", "sabah": "صباح", "masa": "مساء", "masaa": "مساء", "el5eer": "الخير",
    "elkheir": "الخير", "elkhair": "الخير", "nour": "النور", "bokra": "بكرة", "bukra": "بكرة",
    "enharda": "النهاردة", "inaharda": "النهاردة", "lesa": "لسه", "ta3ala": "تعالى", "ta3al": "تعال",
    # Egyptian words the letter rules get wrong: 2 for qaf, and nouns ending in -a
    # that are written with ta marbuta.
    "3ayez": "عايز", "3ayza": "عايزة", "3ayz": "عايز", "3ayzin": "عايزين", "3ayezin": "عايزين",
    "3awez": "عاوز", "3awza": "عاوزة", "3awzin": "عاوزين",
    "a2ol": "اقول", "a2olak": "اقولك", "a2olk": "اقولك", "a2olo": "اقوله", "a2olha": "اقولها",
    "7aga": "حاجة", "7agat": "حاجات", "7agteen": "حاجتين",
    "3ashan": "عشان", "3ala4an": "عشان", "ma3a": "مع", "ma3aya": "معايا", "ma3ak": "معاك",
    "hona": "هنا", "hena": "هنا", "bara": "برا", "gowa": "جوه",
    "keda": "كده", "kda": "كده", "awwy": "اوي", "khales": "خالص",
    # pronouns, common verbs and nouns the letter rules mangle
    "howa": "هو", "howwa": "هو", "heya": "هي", "heia": "هي", "homa": "هم", "hom": "هم",
    "e7na": "احنا", "ehna": "احنا", "2ahwa": "قهوة", "2alb": "قلب", "2alby": "قلبي",
    "raye7": "رايح", "ray7": "رايح", "rayha": "رايحة", "gay": "جاي", "gayya": "جاية",
    "y2ol": "يقول", "t2ol": "تقول", "n2ol": "نقول", "2ol": "قول", "2olt": "قلت",
    "by2ol": "بيقول", "bet2ol": "بتقول",
}

# Words ending in -a that keep a plain alef (adverbs and particles, not nouns).
_KEEP_FINAL_A = {"hona", "hena", "bara", "gowa", "wara", "fo2", "ta7t"}

_TOKEN = re.compile(r"[A-Za-z0-9']+")
_PREFIX_AL = re.compile(r"^(el|al)(?=[a-z0-9']{2,})", re.I)


def _convert_word(w: str) -> str:
    lw = w.lower()
    if lw in LEXICON:
        return LEXICON[lw]
    # definite article
    m = _PREFIX_AL.match(lw)
    if m:
        rest = lw[m.end():]
        return "ال" + _convert_word(rest)
    out = []
    i, n = 0, len(lw)
    while i < n:
        for dg, ar in _DIGRAPHS:
            if lw.startswith(dg, i):
                out.append(ar); i += len(dg); break
        else:
            c = lw[i]
            if c in _DIGIT_MAP:
                out.append(_DIGIT_MAP[c])
            elif c in _LETTERS:
                out.append(_LETTERS[c])
            elif c in "aeiou":
                if i == 0:
                    out.append(_VOWELS_INITIAL[c])
                elif i == n - 1:
                    if c == "a" and n >= 4 and lw not in _KEEP_FINAL_A:
                        out.append("ة")  # word-final -a is usually ta marbuta (madrasa -> مدرسة)
                    else:
                        out.append(_VOWELS_FINAL[c])
                elif c in "ou" and out and out[-1] != "و":
                    out.append("و")      # long o/u is usually written
                elif c == "i" and i + 1 < n and out and out[-1] != "ي":
                    out.append("ي")      # medial i is often a long vowel in chat spelling
                # short a/e inside a word: omitted (not written in Arabic)
            elif c == "'":
                pass
            i += 1
    return "".join(out)


def is_arabizi(text: str) -> bool:
    """True if text looks like Latin-script Arabic: Latin letters plus Arabizi digits or known words."""
    toks = [t.lower() for t in _TOKEN.findall(text)]
    if not toks or re.search("[\u0600-\u06FF]", text):
        return False
    hits = sum(1 for t in toks if t in LEXICON or re.search(r"[a-z][23567895]|[23567895][a-z]", t))
    return hits / len(toks) >= 0.25


def arabizi_to_arabic(text: str) -> str:
    """Convert Arabizi words to Arabic script, leaving punctuation, spaces and Arabic text intact.
    Pure numbers (e.g. '2024', '10') stay as digits."""
    def repl(m):
        tok = m.group(0)
        if tok.isdigit():
            return tok
        return _convert_word(tok)
    return _TOKEN.sub(repl, text).replace("?", "؟").replace(",", "،") if _TOKEN.search(text) else text
