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
    NEAR_FRONT = 1
    CENTRAL = 2
    NEAR_BACK = 3
    NEAR_BACk = 3
    BACK = 4

class pul_cons_vertical(Enum):
    CLOSE = 0
    NEAR_CLOSE = 1
    CLOSE_MID = 2
    MID = 3
    OPEN_MID = 5
    NEAR_OPEN = 6
    OPEN = 7

TENSE = "tense"
ROUND = "round"

PULMONIC_VOWELS = {
    # --- CLOSE ---
    "i": [{"manner": pul_cons_vertical.CLOSE, "place": pul_cons_horizontal.FRONT, ROUND: False, TENSE: True}],
    "y": [{"manner": pul_cons_vertical.CLOSE, "place": pul_cons_horizontal.FRONT, ROUND: True, TENSE: True}],
    "ɨ": [{"manner": pul_cons_vertical.CLOSE, "place": pul_cons_horizontal.CENTRAL, ROUND: False, TENSE: True}],
    "ʉ": [{"manner": pul_cons_vertical.CLOSE, "place": pul_cons_horizontal.CENTRAL, ROUND: True, TENSE: True}],
    "ɯ": [{"manner": pul_cons_vertical.CLOSE, "place": pul_cons_horizontal.NEAR_BACK, ROUND: True, TENSE: True}],
    "u": [{"manner": pul_cons_vertical.CLOSE, "place": pul_cons_horizontal.BACK, ROUND: True, TENSE: True}],

    # --- NEAR-CLOSE ---
    "ɪ": [{"manner": pul_cons_vertical.NEAR_CLOSE, "place": pul_cons_horizontal.NEAR_FRONT, ROUND: False, TENSE: False}],
    "ʏ": [{"manner": pul_cons_vertical.NEAR_CLOSE, "place": pul_cons_horizontal.NEAR_FRONT, ROUND: True, TENSE: False}],
    "ʊ": [{"manner": pul_cons_vertical.NEAR_CLOSE, "place": pul_cons_horizontal.NEAR_BACK, ROUND: True, TENSE: False}],

    # --- CLOSE-MID ---
    "e": [{"manner": pul_cons_vertical.CLOSE_MID, "place": pul_cons_horizontal.FRONT, ROUND: False, TENSE: True}],
    "ø": [{"manner": pul_cons_vertical.CLOSE_MID, "place": pul_cons_horizontal.FRONT, ROUND: True, TENSE: True}],
    "ɘ": [{"manner": pul_cons_vertical.CLOSE_MID, "place": pul_cons_horizontal.CENTRAL, ROUND: False, TENSE: True}],
    "ɵ": [{"manner": pul_cons_vertical.CLOSE_MID, "place": pul_cons_horizontal.CENTRAL, ROUND: True, TENSE: True}],
    "ɤ": [{"manner": pul_cons_vertical.CLOSE_MID, "place": pul_cons_horizontal.NEAR_BACK, ROUND: True, TENSE: True}],
    "o": [{"manner": pul_cons_vertical.CLOSE_MID, "place": pul_cons_horizontal.BACK, ROUND: True, TENSE: True}],

    # --- MID ---
    "ə": [{"manner": pul_cons_vertical.MID, "place": pul_cons_horizontal.CENTRAL, ROUND: False, TENSE: False}],

    # --- OPEN-MID ---
    "ɛ": [{"manner": pul_cons_vertical.OPEN_MID, "place": pul_cons_horizontal.FRONT, ROUND: False, TENSE: False}],
    "œ": [{"manner": pul_cons_vertical.OPEN_MID, "place": pul_cons_horizontal.FRONT, ROUND: True, TENSE: False}],
    "ɜ": [{"manner": pul_cons_vertical.OPEN_MID, "place": pul_cons_horizontal.CENTRAL, ROUND: False, TENSE: True}],
    "ɞ": [{"manner": pul_cons_vertical.OPEN_MID, "place": pul_cons_horizontal.CENTRAL, ROUND: True, TENSE: True}],
    "ʌ": [{"manner": pul_cons_vertical.OPEN_MID, "place": pul_cons_horizontal.NEAR_BACK, ROUND: False, TENSE: False}],
    "ɔ": [{"manner": pul_cons_vertical.OPEN_MID, "place": pul_cons_horizontal.BACK, ROUND: True, TENSE: False}],

    # --- NEAR-OPEN ---
    "æ": [{"manner": pul_cons_vertical.NEAR_OPEN, "place": pul_cons_horizontal.FRONT, ROUND: False, TENSE: True}],
    "ɐ": [{"manner": pul_cons_vertical.NEAR_OPEN, "place": pul_cons_horizontal.CENTRAL, ROUND: False, TENSE: True}],

    # --- OPEN ---
    "a": [{"manner": pul_cons_vertical.OPEN, "place": pul_cons_horizontal.FRONT, ROUND: False, TENSE: True}],
    "ɶ": [{"manner": pul_cons_vertical.OPEN, "place": pul_cons_horizontal.FRONT, ROUND: True, TENSE: False}],
    "ɑ": [{"manner": pul_cons_vertical.OPEN, "place": pul_cons_horizontal.BACK, ROUND: False, TENSE: True}],
    "ɒ": [{"manner": pul_cons_vertical.OPEN, "place": pul_cons_horizontal.BACK, ROUND: False, TENSE: False}],
}