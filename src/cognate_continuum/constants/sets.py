"""
sets
"""

VOWELS = frozenset("aeiouyɑæɛɪɔʊɜəøœɐĩũẽõɨʏʌɒ")

ENGLISH_MULTI_CHAR_VOWELS = [
    "əʊ",
    "aʊ",
    "wə",
    "ɑɪ",
    "aɪ",
    "eɪ",
    "jə",
    "ɔɪ",
    "ʌɪ",
    "ɪə",
    "ʊə",
    "oʊ",
    "ju",
    "wɪ",
]

SPANISH_MULTI_CHAR_VOWELS = [
    "au",
    "aj",
    "eu",
    "ej",
    "ja",
    "je",
    "jo",
    "ju",
    "oj",
    "wa",
    "we",
    "wi",
    "wo",
]

MULTI_CHAR_VOWELS = list(dict.fromkeys(
    ENGLISH_MULTI_CHAR_VOWELS + SPANISH_MULTI_CHAR_VOWELS
))
MULTI_CHAR_CONSONANTS = ("d͡ʒ", "t͡ʃ", "dʒ", "tʃ")

UPPER_TIE_BAR = "\u0361" #  ͡
LOWER_TIE_BAR = "\u035C" #   ͜
TIE_BARS = (UPPER_TIE_BAR, LOWER_TIE_BAR)
