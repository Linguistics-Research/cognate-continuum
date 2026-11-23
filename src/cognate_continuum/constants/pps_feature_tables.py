from enum import Enum

class pul_cons_manner:
    PLOSIVE = 0
    NASAL = 1
    TRILL = 2
    TAP_FLAP = 3
    FRICATIVE = 4
    LATERAL_FRICATIVE = 5
    APPROXIMANT = 6
    LATERAL_APPROXIMANT = 7


class pul_cons_place(Enum):
    BILABIAL = 0
    LABIODENTAL = 1
    DENTAL = 2
    ALVEOLAR = 3
    POSTALVEOLAR = 4
    PALATO_ALVEOLAR = 4
    RETROFLEX = 5
    ALVEOLO_PALATAL = 6
    PALATAL = 7
    VELAR = 8
    UVULAR = 9
    PHARYNGEAL = 10
    PHARYNGEAL_EPIGLOTTAL = 10
    GLOTTAL = 11


class pul_cons_voicing(Enum):
    LABIAL = 0
    CORNAL = 1
    DORSAL = 2
    LARYNGEAL = 3

PULMONIC_CONSONANTS = {
    # --- PLOSIVES ---
    "p": [{"manner": pul_cons_manner.PLOSIVE, "place": pul_cons_place.BILABIAL, "voice": pul_cons_voicing.LABIAL}],
    "b": [{"manner": pul_cons_manner.PLOSIVE, "place": pul_cons_place.BILABIAL, "voice": pul_cons_voicing.LABIAL}],
    "t": [{"manner": pul_cons_manner.PLOSIVE, "place": pul_cons_place.ALVEOLAR, "voice": pul_cons_voicing.CORNAL}],
    "d": [{"manner": pul_cons_manner.PLOSIVE, "place": pul_cons_place.ALVEOLAR, "voice": pul_cons_voicing.CORNAL}],
    "ʈ": [{"manner": pul_cons_manner.PLOSIVE, "place": pul_cons_place.RETROFLEX, "voice": pul_cons_voicing.CORNAL}],
    "ɖ": [{"manner": pul_cons_manner.PLOSIVE, "place": pul_cons_place.RETROFLEX, "voice": pul_cons_voicing.CORNAL}],
    "c": [{"manner": pul_cons_manner.PLOSIVE, "place": pul_cons_place.PALATAL, "voice": pul_cons_voicing.DORSAL}],
    "ɟ": [{"manner": pul_cons_manner.PLOSIVE, "place": pul_cons_place.PALATAL, "voice": pul_cons_voicing.DORSAL}],
    "k": [{"manner": pul_cons_manner.PLOSIVE, "place": pul_cons_place.VELAR, "voice": pul_cons_voicing.DORSAL}],
    "g": [{"manner": pul_cons_manner.PLOSIVE, "place": pul_cons_place.VELAR, "voice": pul_cons_voicing.DORSAL}],
    "ɡ": [{"manner": pul_cons_manner.PLOSIVE, "place": pul_cons_place.VELAR, "voice": pul_cons_voicing.DORSAL}],
    "q": [{"manner": pul_cons_manner.PLOSIVE, "place": pul_cons_place.UVULAR, "voice": pul_cons_voicing.DORSAL}],
    "ɢ": [{"manner": pul_cons_manner.PLOSIVE, "place": pul_cons_place.UVULAR, "voice": pul_cons_voicing.DORSAL}],
    "ʔ": [{"manner": pul_cons_manner.PLOSIVE, "place": pul_cons_place.GLOTTAL, "voice": pul_cons_voicing.LARYNGEAL}],

    # --- NASALS ---
    "m": [{"manner": pul_cons_manner.NASAL, "place": pul_cons_place.BILABIAL, "voice": pul_cons_voicing.LABIAL}],
    "ɱ": [{"manner": pul_cons_manner.NASAL, "place": pul_cons_place.LABIODENTAL, "voice": pul_cons_voicing.LABIAL}],
    "n": [{"manner": pul_cons_manner.NASAL, "place": pul_cons_place.ALVEOLAR, "voice": pul_cons_voicing.CORNAL}],
    "ɳ": [{"manner": pul_cons_manner.NASAL, "place": pul_cons_place.RETROFLEX, "voice": pul_cons_voicing.CORNAL}],
    "ɲ": [{"manner": pul_cons_manner.NASAL, "place": pul_cons_place.PALATAL, "voice": pul_cons_voicing.DORSAL}],
    "ŋ": [{"manner": pul_cons_manner.NASAL, "place": pul_cons_place.VELAR, "voice": pul_cons_voicing.DORSAL}],
    "ɴ": [{"manner": pul_cons_manner.NASAL, "place": pul_cons_place.UVULAR, "voice": pul_cons_voicing.DORSAL}],

    # --- TRILLS ---
    "ʙ": [{"manner": pul_cons_manner.TRILL, "place": pul_cons_place.BILABIAL, "voice": pul_cons_voicing.LABIAL}],
    "r": [{"manner": pul_cons_manner.TRILL, "place": pul_cons_place.ALVEOLAR, "voice": pul_cons_voicing.CORNAL}],
    "ʀ": [{"manner": pul_cons_manner.TRILL, "place": pul_cons_place.UVULAR, "voice": pul_cons_voicing.DORSAL}],
    "ʜ": [{"manner": pul_cons_manner.TRILL, "place": pul_cons_place.PHARYNGEAL, "voice": pul_cons_voicing.LARYNGEAL}],
    "ʢ": [{"manner": pul_cons_manner.TRILL, "place": pul_cons_place.PHARYNGEAL, "voice": pul_cons_voicing.LARYNGEAL}],

    # --- TAPS OR FLAPS ---
    "ⱱ": [{"manner": pul_cons_manner.TAP_FLAP, "place": pul_cons_place.LABIODENTAL, "voice": pul_cons_voicing.LABIAL}],
    "ɾ": [{"manner": pul_cons_manner.TAP_FLAP, "place": pul_cons_place.ALVEOLAR, "voice": pul_cons_voicing.CORNAL}],
    "ɽ": [{"manner": pul_cons_manner.TAP_FLAP, "place": pul_cons_place.RETROFLEX, "voice": pul_cons_voicing.CORNAL}],

    # --- FRICATIVES ---
    "ɸ": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.BILABIAL, "voice": pul_cons_voicing.LABIAL}],
    "β": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.BILABIAL, "voice": pul_cons_voicing.LABIAL}],
    "f": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.LABIODENTAL, "voice": pul_cons_voicing.LABIAL}],
    "v": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.LABIODENTAL, "voice": pul_cons_voicing.LABIAL}],
    "θ": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.DENTAL, "voice": pul_cons_voicing.CORNAL}],
    "ð": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.DENTAL, "voice": pul_cons_voicing.CORNAL}],
    "s": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.ALVEOLAR, "voice": pul_cons_voicing.CORNAL}],
    "z": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.ALVEOLAR, "voice": pul_cons_voicing.CORNAL}],
    "ʃ": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.POSTALVEOLAR, "voice": pul_cons_voicing.CORNAL}],
    "ʒ": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.POSTALVEOLAR, "voice": pul_cons_voicing.CORNAL}],
    "ʂ": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.RETROFLEX, "voice": pul_cons_voicing.CORNAL}],
    "ʐ": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.RETROFLEX, "voice": pul_cons_voicing.CORNAL}],
    "ç": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.PALATAL, "voice": pul_cons_voicing.DORSAL}],
    "ʝ": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.PALATAL, "voice": pul_cons_voicing.DORSAL}],
    "x": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.VELAR, "voice": pul_cons_voicing.DORSAL}],
    "ɣ": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.VELAR, "voice": pul_cons_voicing.DORSAL}],
    "χ": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.UVULAR, "voice": pul_cons_voicing.DORSAL}],
    "ʁ": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.UVULAR, "voice": pul_cons_voicing.DORSAL}],
    "ħ": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.PHARYNGEAL, "voice": pul_cons_voicing.LARYNGEAL}],
    "ʕ": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.PHARYNGEAL, "voice": pul_cons_voicing.LARYNGEAL}],
    "h": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.GLOTTAL, "voice": pul_cons_voicing.LARYNGEAL}],
    "ɦ": [{"manner": pul_cons_manner.FRICATIVE, "place": pul_cons_place.GLOTTAL, "voice": pul_cons_voicing.LARYNGEAL}],

    # --- LATERAL FRICATIVES ---
    "ɬ": [{"manner": pul_cons_manner.LATERAL_FRICATIVE, "place": pul_cons_place.ALVEOLAR, "voice": pul_cons_voicing.CORNAL}],
    "ɮ": [{"manner": pul_cons_manner.LATERAL_FRICATIVE, "place": pul_cons_place.ALVEOLAR, "voice": pul_cons_voicing.CORNAL}],

    # --- APPROXIMANTS ---
    "ʋ": [{"manner": pul_cons_manner.APPROXIMANT, "place": pul_cons_place.LABIODENTAL, "voice": pul_cons_voicing.LABIAL}],
    "ɹ": [{"manner": pul_cons_manner.APPROXIMANT, "place": pul_cons_place.ALVEOLAR, "voice": pul_cons_voicing.CORNAL}],
    "ɻ": [{"manner": pul_cons_manner.APPROXIMANT, "place": pul_cons_place.RETROFLEX, "voice": pul_cons_voicing.CORNAL}],
    "j": [{"manner": pul_cons_manner.APPROXIMANT, "place": pul_cons_place.PALATAL, "voice": pul_cons_voicing.DORSAL}],
    "ɰ": [{"manner": pul_cons_manner.APPROXIMANT, "place": pul_cons_place.VELAR, "voice": pul_cons_voicing.DORSAL}],

    # --- LATERAL APPROXIMANTS ---
    "l": [{"manner": pul_cons_manner.LATERAL_APPROXIMANT, "place": pul_cons_place.ALVEOLAR, "voice": pul_cons_voicing.CORNAL}],
    "ɭ": [{"manner": pul_cons_manner.LATERAL_APPROXIMANT, "place": pul_cons_place.RETROFLEX, "voice": pul_cons_voicing.CORNAL}],
    "ʎ": [{"manner": pul_cons_manner.LATERAL_APPROXIMANT, "place": pul_cons_place.PALATAL, "voice": pul_cons_voicing.DORSAL}],
    "ʟ": [{"manner": pul_cons_manner.LATERAL_APPROXIMANT, "place": pul_cons_place.VELAR, "voice": pul_cons_voicing.DORSAL}],
}

class pul_cons_horizontal(Enum):
    FRONT = 0
    CENTRAL = 1
    BACK = 2

class pul_cons_vertical(Enum):
    CLOSE = 0
    MID = 1
    OPEN = 2

TENSE = "tense"
ROUND = "round"

PULMONIC_VOWELS = {
    # --- CLOSE ---
    "i": [{"openness": pul_cons_vertical.CLOSE, "backness": pul_cons_horizontal.FRONT, ROUND: False, TENSE: True}],
    "y": [{"openness": pul_cons_vertical.CLOSE, "backness": pul_cons_horizontal.FRONT, ROUND: True, TENSE: True}],
    "ɨ": [{"openness": pul_cons_vertical.CLOSE, "backness": pul_cons_horizontal.CENTRAL, ROUND: False, TENSE: True}],
    "ʉ": [{"openness": pul_cons_vertical.CLOSE, "backness": pul_cons_horizontal.CENTRAL, ROUND: True, TENSE: True}],
    "ɯ": [{"openness": pul_cons_vertical.CLOSE, "backness": pul_cons_horizontal.BACK, ROUND: True, TENSE: True}],
    "u": [{"openness": pul_cons_vertical.CLOSE, "backness": pul_cons_horizontal.BACK, ROUND: True, TENSE: True}],

    # --- NEAR-CLOSE ---
    "ɪ": [{"openness": pul_cons_vertical.CLOSE, "backness": pul_cons_horizontal.FRONT, ROUND: False, TENSE: False}],
    "ʊ": [{"openness": pul_cons_vertical.CLOSE, "backness": pul_cons_horizontal.BACK, ROUND: True, TENSE: False}],
    "ʏ": [{"openness": pul_cons_vertical.MID, "backness": pul_cons_horizontal.FRONT, ROUND: True, TENSE: False}],

    # --- CLOSE-MID ---
    "e": [{"openness": pul_cons_vertical.MID, "backness": pul_cons_horizontal.FRONT, ROUND: False, TENSE: True}],
    "ø": [{"openness": pul_cons_vertical.MID, "backness": pul_cons_horizontal.FRONT, ROUND: True, TENSE: True}],
    "ɘ": [{"openness": pul_cons_vertical.MID, "backness": pul_cons_horizontal.CENTRAL, ROUND: False, TENSE: True}],
    "ɵ": [{"openness": pul_cons_vertical.MID, "backness": pul_cons_horizontal.CENTRAL, ROUND: True, TENSE: True}],
    "ɤ": [{"openness": pul_cons_vertical.MID, "backness": pul_cons_horizontal.BACK, ROUND: True, TENSE: True}],
    "o": [{"openness": pul_cons_vertical.MID, "backness": pul_cons_horizontal.BACK, ROUND: True, TENSE: True}],

    # --- MID ---
    "ə": [{"openness": pul_cons_vertical.MID, "backness": pul_cons_horizontal.CENTRAL, ROUND: False, TENSE: False}],

    # --- OPEN-MID ---
    "ɛ": [{"openness": pul_cons_vertical.MID, "backness": pul_cons_horizontal.FRONT, ROUND: False, TENSE: False}],
    "œ": [{"openness": pul_cons_vertical.MID, "backness": pul_cons_horizontal.FRONT, ROUND: True, TENSE: False}],
    "ɜ": [{"openness": pul_cons_vertical.MID, "backness": pul_cons_horizontal.CENTRAL, ROUND: False, TENSE: True}],
    "ɞ": [{"openness": pul_cons_vertical.MID, "backness": pul_cons_horizontal.CENTRAL, ROUND: True, TENSE: True}],
    "ʌ": [{"openness": pul_cons_vertical.MID, "backness": pul_cons_horizontal.CENTRAL, ROUND: False, TENSE: False}],
    "ɔ": [{"openness": pul_cons_vertical.MID, "backness": pul_cons_horizontal.CENTRAL, ROUND: True, TENSE: False}],

    # --- NEAR-OPEN ---
    "æ": [{"openness": pul_cons_vertical.OPEN, "backness": pul_cons_horizontal.FRONT, ROUND: False, TENSE: True}],
    "ɐ": [{"openness": pul_cons_vertical.OPEN, "backness": pul_cons_horizontal.CENTRAL, ROUND: False, TENSE: True}],

    # --- OPEN ---
    "a": [{"openness": pul_cons_vertical.OPEN, "backness": pul_cons_horizontal.FRONT, ROUND: False, TENSE: True}],
    "ɶ": [{"openness": pul_cons_vertical.OPEN, "backness": pul_cons_horizontal.FRONT, ROUND: True, TENSE: False}],
    "ɑ": [{"openness": pul_cons_vertical.OPEN, "backness": pul_cons_horizontal.BACK, ROUND: False, TENSE: True}],
    "ɒ": [{"openness": pul_cons_vertical.OPEN, "backness": pul_cons_horizontal.BACK, ROUND: False, TENSE: False}],
}

SIMILAR_TOKENS = {
    frozenset(["ʃ", "l"]),
    frozenset(["ju", "u"]),
    frozenset(["ɹ", "r"]),
    frozenset(["ɜ", "e"]),
    frozenset(["b", "β"]),
    frozenset(["ɪ", "i"]),
    frozenset(["æ", "a"]),
    frozenset(["ə", "a"]),
    frozenset(["ɪ", "e"])
}
