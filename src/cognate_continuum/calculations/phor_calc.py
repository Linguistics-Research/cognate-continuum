"""
backend.modules.calculations.phor_calc
"""

from enum import Enum
import math, statistics
from Levenshtein import distance as standard_lev_distance
import textdistance
# from typing import List, Tuple
import unicodedata
import regex as re 
from ..transformations import PHORTransform
from .utils_calc import matrix_builder
# from ..constants import types

# PHOR calculation costs
NORMALIZATION = 5.0
MAX_COST = 2.0
BASE_PENALTY = 0.4

class PHORCalc:
    """
    Docstring for PHORCalc
    """

    """
    PHOR Tables enums 
    """
    # Place (not used in phonome distance calculation)
    class Place(Enum):
        LABIAL = 0
        CORONAL = 1
        DORSAL = 2
        RADICAL = 3
        LARYNGEAL = 4

    # Subplace = Column for table 1
    class Subplace(Enum):
        BILABIAL = 0
        LABIODENTAL = 1
        DENTAL = 2
        ALVEOLAR = 3
        PALATO_ALVEOLAR = 4
        RETROFLEX = 5
        ALVEOLO_PALATAL = 6
        PALATAL = 7
        VELAR = 8
        UVULAR = 9
        PHARYNGEAL_EPIGLOTTAL = 10
        GLOTTAL = 11

    # Manner = Row for table 1
    class Manner(Enum):
        PLOSIVE = 0
        NASAL = 1
        TRILL = 2
        TAP_FLAP = 3
        FRICATIVE = 4
        LATERAL_FRICATIVE = 5
        APPROXIMANT = 6
        LATERAL_APPROXIMANT = 7

    # Table 3 & 4 Column
    class ColumnValues(Enum):
        FRONT = 0
        NEAR_FRONT = 1
        CENTRAL = 2
        NEAR_BACK = 3
        BACK = 4

    # Table 3 & 4 Row
    class RowValues(Enum):
        CLOSE = 0
        CLOSE_CLOSE_MID = 1
        CLOSE_MID = 2
        CLOSE_MID_OPEN_MID = 3
        OPEN_MID = 4
        OPEN_MID_OPEN = 5
        OPEN = 6

    # Types used for penalties
    class Penalization(Enum):
        LONG_VOWEL = BASE_PENALTY
        DIPHTHONG = BASE_PENALTY
        BORROWED = BASE_PENALTY
        AFFRICATE_OR_CO_ARTICULATE_CONSONANT = BASE_PENALTY
        NONE = 0.0
        SHORT_VOWEL = 0.0

    '''
    Tables for PHOR calculations
    '''
    PHOR_TABLES = {
        # ==== TABLE 2 - Consonants ====
        # --- PLOSIVES (row 0)
        "p": ([{"row": Manner.PLOSIVE, "col": Subplace.BILABIAL}], Penalization.NONE), 
        "b": ([{"row": Manner.PLOSIVE, "col": Subplace.BILABIAL}], Penalization.NONE),  
        "pf": ([{"row": Manner.PLOSIVE, "col": Subplace.BILABIAL}, {"row": Manner.FRICATIVE, "col": Subplace.LABIODENTAL}], Penalization.AFFRICATE_OR_CO_ARTICULATE_CONSONANT),  
        "t": ([{"row": Manner.PLOSIVE, "col": Subplace.ALVEOLAR}], Penalization.NONE),  
        "d": ([{"row": Manner.PLOSIVE, "col": Subplace.ALVEOLAR}], Penalization.NONE),  
        "ʦ": ([{"row": Manner.PLOSIVE, "col": Subplace.ALVEOLAR}, {"row": Manner.FRICATIVE, "col": Subplace.ALVEOLAR}], Penalization.AFFRICATE_OR_CO_ARTICULATE_CONSONANT),  
        "tʃ": ([{"row": Manner.PLOSIVE, "col": Subplace.ALVEOLAR}, {"row": Manner.FRICATIVE, "col": Subplace.PALATO_ALVEOLAR}], Penalization.AFFRICATE_OR_CO_ARTICULATE_CONSONANT),  
        "dʒ": ([{"row": Manner.PLOSIVE, "col": Subplace.ALVEOLAR}, {"row": Manner.FRICATIVE, "col": Subplace.PALATO_ALVEOLAR}], Penalization.AFFRICATE_OR_CO_ARTICULATE_CONSONANT),  
        "k": ([{"row": Manner.PLOSIVE, "col": Subplace.VELAR}], Penalization.NONE),  
        "g": ([{"row": Manner.PLOSIVE, "col": Subplace.VELAR}], Penalization.NONE),  
        "ɡ": ([{"row": Manner.PLOSIVE, "col": Subplace.VELAR}], Penalization.NONE),
        "kw": ([{"row": Manner.PLOSIVE, "col": Subplace.VELAR}, {"row": Manner.APPROXIMANT, "col": Subplace.BILABIAL}], Penalization.AFFRICATE_OR_CO_ARTICULATE_CONSONANT),  
        "ɡw": ([{"row": Manner.PLOSIVE, "col": Subplace.VELAR}, {"row": Manner.APPROXIMANT, "col": Subplace.BILABIAL}], Penalization.AFFRICATE_OR_CO_ARTICULATE_CONSONANT),    
        # NASALS (row 1)
        "m": ([{"row": Manner.NASAL, "col": Subplace.BILABIAL}], Penalization.NONE),
        "n": ([{"row": Manner.NASAL, "col": Subplace.ALVEOLAR}], Penalization.NONE),
        "ɱ": ([{"row": Manner.NASAL, "col": Subplace.LABIODENTAL}], Penalization.NONE),       
        "ɲ": ([{"row": Manner.NASAL, "col": Subplace.PALATAL}], Penalization.NONE),           
        "ŋ": ([{"row": Manner.NASAL, "col": Subplace.VELAR}], Penalization.NONE),             
        # TRILLS (row 2)
        "r": ([{"row": Manner.TRILL, "col": Subplace.ALVEOLAR}], Penalization.NONE),         
        # TAPS or FLAPS (row 3)
        "ɾ": ([{"row": Manner.TAP_FLAP, "col": Subplace.ALVEOLAR}], Penalization.NONE),     
        # FRICATIVES (row 4)
        "β": ([{"row": Manner.FRICATIVE, "col": Subplace.BILABIAL}], Penalization.NONE),       
        "f": ([{"row": Manner.FRICATIVE, "col": Subplace.LABIODENTAL}], Penalization.NONE),       
        "v": ([{"row": Manner.FRICATIVE, "col": Subplace.LABIODENTAL}], Penalization.NONE),      
        "θ": ([{"row": Manner.FRICATIVE, "col": Subplace.DENTAL}], Penalization.NONE),          
        "ð": ([{"row": Manner.FRICATIVE, "col": Subplace.DENTAL}], Penalization.NONE),          
        "s": ([{"row": Manner.FRICATIVE, "col": Subplace.ALVEOLAR}], Penalization.NONE),  
        "s̺": ([{"row": Manner.FRICATIVE, "col": Subplace.ALVEOLAR}], Penalization.NONE),       
        "z": ([{"row": Manner.FRICATIVE, "col": Subplace.ALVEOLAR}], Penalization.NONE), 
        "z̺": ([{"row": Manner.FRICATIVE, "col": Subplace.ALVEOLAR}], Penalization.NONE),  
        "ʃ": ([{"row": Manner.FRICATIVE, "col": Subplace.PALATO_ALVEOLAR}], Penalization.NONE), 
        "ʒ": ([{"row": Manner.FRICATIVE, "col": Subplace.PALATO_ALVEOLAR}], Penalization.NONE), 
        "ç": ([{"row": Manner.FRICATIVE, "col": Subplace.PALATAL}], Penalization.NONE), 
        "ʝ": ([{"row": Manner.FRICATIVE, "col": Subplace.PALATAL}], Penalization.NONE), 
        "x": ([{"row": Manner.FRICATIVE, "col": Subplace.VELAR}], Penalization.NONE),            
        "γ": ([{"row": Manner.FRICATIVE, "col": Subplace.VELAR}], Penalization.NONE),            
        "ʁ": ([{"row": Manner.FRICATIVE, "col": Subplace.UVULAR}], Penalization.NONE),          
        "h": ([{"row": Manner.FRICATIVE, "col": Subplace.GLOTTAL}], Penalization.NONE),
        # APPROXIMANTS (row 6)
        "w": ([{"row": Manner.APPROXIMANT, "col": Subplace.BILABIAL}], Penalization.NONE),       
        "ɹ": ([{"row": Manner.APPROXIMANT, "col": Subplace.ALVEOLAR}], Penalization.NONE),
        "ɹ̠": ([{"row": Manner.APPROXIMANT, "col": Subplace.ALVEOLAR}], Penalization.NONE),  
        "j": ([{"row": Manner.APPROXIMANT, "col": Subplace.PALATAL}], Penalization.NONE),        
        # LATERAL APPROXIMANTS (row 7)
        "l": ([{"row": Manner.LATERAL_APPROXIMANT, "col": Subplace.ALVEOLAR}], Penalization.NONE),  
        "ɫ": ([{"row": Manner.LATERAL_APPROXIMANT, "col": Subplace.ALVEOLAR}], Penalization.NONE),  
        "ʎ": ([{"row": Manner.LATERAL_APPROXIMANT, "col": Subplace.ALVEOLO_PALATAL}], Penalization.NONE), 
        "ʎ̟": ([{"row": Manner.LATERAL_APPROXIMANT, "col": Subplace.ALVEOLO_PALATAL}], Penalization.NONE),

        # Table 2 DISC* for affricates/co-articulated consonants
        # pf
        "+": ([{"row": Manner.PLOSIVE, "col": Subplace.BILABIAL}, {"row": Manner.FRICATIVE, "col": Subplace.LABIODENTAL}], Penalization.AFFRICATE_OR_CO_ARTICULATE_CONSONANT), 
        # tʃ
        "J": ([{"row": Manner.PLOSIVE, "col": Subplace.ALVEOLAR}, {"row": Manner.FRICATIVE, "col": Subplace.PALATO_ALVEOLAR}], Penalization.AFFRICATE_OR_CO_ARTICULATE_CONSONANT), 
        # dʒ
        "_": ([{"row": Manner.PLOSIVE, "col": Subplace.ALVEOLAR}, {"row": Manner.FRICATIVE, "col": Subplace.PALATO_ALVEOLAR}], Penalization.AFFRICATE_OR_CO_ARTICULATE_CONSONANT),  
        # kw
        "¤": ([{"row": Manner.PLOSIVE, "col": Subplace.VELAR}, {"row": Manner.APPROXIMANT, "col": Subplace.BILABIAL}], Penalization.AFFRICATE_OR_CO_ARTICULATE_CONSONANT),   
        # ɡw  
        "Ȅ": ([{"row": Manner.PLOSIVE, "col": Subplace.VELAR}, {"row": Manner.APPROXIMANT, "col": Subplace.BILABIAL}], Penalization.AFFRICATE_OR_CO_ARTICULATE_CONSONANT),   
        # γw  
        "ű": ([{"row": Manner.FRICATIVE, "col": Subplace.VELAR}, {"row": Manner.APPROXIMANT, "col": Subplace.BILABIAL}], Penalization.AFFRICATE_OR_CO_ARTICULATE_CONSONANT),   

        # ==== TABLE 3 - Short (oral and nasal) vowel====
        # Front vowels
        "i": ([{"row": RowValues.CLOSE, "col": ColumnValues.FRONT}], Penalization.SHORT_VOWEL),
        "ĩ": ([{"row": RowValues.CLOSE, "col": ColumnValues.FRONT}], Penalization.SHORT_VOWEL),
        "e": ([{"row": RowValues.CLOSE_MID, "col": ColumnValues.FRONT}], Penalization.SHORT_VOWEL),
        "ẽ": ([{"row": RowValues.CLOSE_MID, "col": ColumnValues.FRONT}], Penalization.SHORT_VOWEL),
        "ø": ([{"row": RowValues.CLOSE_MID, "col": ColumnValues.FRONT}], Penalization.SHORT_VOWEL),
        "ɛ": ([{"row": RowValues.OPEN_MID, "col": ColumnValues.FRONT}], Penalization.SHORT_VOWEL),
        "œ": ([{"row": RowValues.OPEN_MID, "col": ColumnValues.FRONT}], Penalization.SHORT_VOWEL),
        "æ": ([{"row": RowValues.OPEN_MID_OPEN, "col": ColumnValues.FRONT}], Penalization.SHORT_VOWEL),
        "a": ([{"row": RowValues.OPEN, "col": ColumnValues.FRONT}], Penalization.SHORT_VOWEL),
        # Near-front vowels
        "ɪ": ([{"row": RowValues.CLOSE_CLOSE_MID,"col": ColumnValues.NEAR_FRONT}], Penalization.SHORT_VOWEL),
        "ʏ": ([{"row": RowValues.CLOSE_CLOSE_MID,"col": ColumnValues.NEAR_FRONT}], Penalization.SHORT_VOWEL),
        # Central vowels
        "ɨ": ([{"row": RowValues.CLOSE, "col": ColumnValues.CENTRAL}], Penalization.SHORT_VOWEL),
        "ə": ([{"row": RowValues.CLOSE_MID_OPEN_MID, "col": ColumnValues.CENTRAL}], Penalization.SHORT_VOWEL),
        "ɜ": ([{"row": RowValues.OPEN_MID, "col": ColumnValues.CENTRAL}], Penalization.SHORT_VOWEL),
        "ɐ": ([{"row": RowValues.OPEN_MID_OPEN, "col": ColumnValues.CENTRAL}], Penalization.SHORT_VOWEL),
        "ɐ̃": ([{"row": RowValues.OPEN_MID_OPEN, "col": ColumnValues.CENTRAL}], Penalization.SHORT_VOWEL), 
        # Near-back vowels
        "ʊ": ([{"row": RowValues.CLOSE_CLOSE_MID, "col": ColumnValues.NEAR_BACK}], Penalization.SHORT_VOWEL),
        # Back vowels
        "u": ([{"row": RowValues.CLOSE, "col": ColumnValues.BACK}], Penalization.SHORT_VOWEL),
        "ũ": ([{"row": RowValues.CLOSE, "col": ColumnValues.BACK}], Penalization.SHORT_VOWEL),
        "o": ([{"row": RowValues.CLOSE_MID, "col": ColumnValues.BACK}], Penalization.SHORT_VOWEL),
        "õ": ([{"row": RowValues.CLOSE_MID, "col": ColumnValues.BACK}], Penalization.SHORT_VOWEL),
        "ʌ": ([{"row": RowValues.OPEN_MID, "col": ColumnValues.BACK}], Penalization.SHORT_VOWEL),
        "ɔ": ([{"row": RowValues.OPEN_MID, "col": ColumnValues.BACK}], Penalization.SHORT_VOWEL),
        "ɑ": ([{"row": RowValues.OPEN, "col": ColumnValues.BACK}], Penalization.SHORT_VOWEL),
        "ɒ": ([{"row": RowValues.OPEN, "col": ColumnValues.BACK}], Penalization.SHORT_VOWEL),

        # ==== TABLE 4  - Long vowels, borrowed vowels and diphthong ====
        # Non-disc versions
        "eɪ": ([{"row": RowValues.CLOSE_MID, "col": ColumnValues.FRONT}, {"row": RowValues.CLOSE_CLOSE_MID, "col": ColumnValues.NEAR_FRONT}], Penalization.DIPHTHONG),
        "aɪ": ([{"row": RowValues.OPEN, "col": ColumnValues.FRONT}, {"row": RowValues.CLOSE_CLOSE_MID, "col": ColumnValues.NEAR_FRONT}], Penalization.DIPHTHONG),
        "aʊ": ([{"row": RowValues.OPEN, "col": ColumnValues.FRONT}, {"row": RowValues.CLOSE_CLOSE_MID, "col": ColumnValues.NEAR_BACK}], Penalization.DIPHTHONG),
        "oʊ": ([{"row": RowValues.CLOSE_CLOSE_MID, "col": ColumnValues.NEAR_BACK}, {"row": RowValues.CLOSE_MID_OPEN_MID, "col": ColumnValues.BACK}], Penalization.DIPHTHONG),
        "əʊ": ([{"row": RowValues.CLOSE_CLOSE_MID, "col": ColumnValues.NEAR_BACK}, {"row": RowValues.CLOSE_MID_OPEN_MID, "col": ColumnValues.CENTRAL}], Penalization.DIPHTHONG),
        "ɛə": ([{"row": RowValues.CLOSE_CLOSE_MID, "col": ColumnValues.CENTRAL}, {"row": RowValues.OPEN_MID, "col": ColumnValues.FRONT}], Penalization.DIPHTHONG),
        # DISC* versions
        "1": ([{"row": RowValues.CLOSE_MID, "col": ColumnValues.FRONT}, {"row": RowValues.CLOSE_CLOSE_MID, "col": ColumnValues.NEAR_FRONT}], Penalization.DIPHTHONG),
        "2": ([{"row": RowValues.OPEN, "col": ColumnValues.FRONT}, {"row": RowValues.CLOSE_CLOSE_MID, "col": ColumnValues.NEAR_FRONT}], Penalization.DIPHTHONG),
        "6": ([{"row": RowValues.OPEN, "col": ColumnValues.FRONT}, {"row": RowValues.CLOSE_CLOSE_MID, "col": ColumnValues.NEAR_BACK}], Penalization.DIPHTHONG),
        "4": ([{"row": RowValues.CLOSE_CLOSE_MID, "col": ColumnValues.NEAR_BACK}, {"row": RowValues.CLOSE_MID_OPEN_MID, "col": ColumnValues.BACK}], Penalization.DIPHTHONG),
        "5": ([{"row": RowValues.CLOSE_CLOSE_MID, "col": ColumnValues.NEAR_BACK}, {"row": RowValues.CLOSE_MID_OPEN_MID, "col": ColumnValues.CENTRAL}], Penalization.DIPHTHONG),
        "8": ([{"row": RowValues.CLOSE_CLOSE_MID, "col": ColumnValues.CENTRAL}, {"row": RowValues.OPEN_MID, "col": ColumnValues.FRONT}], Penalization.DIPHTHONG),
    }

    two_char_disc_star = {
        "eɪ": "1",
        "aɪ": "2",
        "aʊ": "3",
        "oʊ": "4",
        "aʊ": "5",
        "aɐ": "ẚ",
        "ɪə": "7",
        "ɛə": "8",
        "ʊə": "9",
        "ɔʏ": "X",
        "pf": "+",
        "tʃ": "J",
        "dʒ": "_",
        "kw": "¤",
        "gw": "Ȅ",
        "gw": "Ȅ",   # fallback if ASCII g slips in
        "γw": "ű",
        ",": "" # weird standarization with ɹ̠
    }

    @staticmethod
    def disc_star_symbol_to_ipa(symbol: str) -> str:
        return next(
            (ipa for ipa, disc_star in PHORCalc.two_char_disc_star.items() if disc_star == symbol),
            symbol,
        )

    def ipa_tokens(s: str) -> list[str]:
        # Tokenize by grapheme cluster so base+combining marks stay together (e.g., ɹ̠, s̺)
        return re.findall(r"\X", s)

    def two_char_disc_star_convert(input_str):
        for k, v in PHORCalc.two_char_disc_star.items():
            input_str = input_str.replace(k, v)
        return input_str
    
    def two_char_disc_star_tokenize(input_str):
        """
        Returns aligned tokens WITHOUT modifying the main converter logic.
        """
        original_str = input_str or ""
        mapping = PHORCalc.two_char_disc_star

        keys = sorted(mapping.keys(), key=len, reverse=True)

        i = 0
        tr_ipa_units = []
        disc_star_units = []

        while i < len(original_str):
            matched_key = None

            for key in keys:
                if original_str.startswith(key, i):
                    matched_key = key
                    break

            if matched_key:
                replacement = mapping[matched_key]
                i += len(matched_key)

                if replacement == "":
                    continue

                tr_ipa_units.append(matched_key)
                disc_star_units.append(replacement)
                continue

            # fallback grapheme
            m = re.match(r"\X", original_str[i:])
            grapheme = m.group(0) if m else original_str[i]

            tr_ipa_units.append(grapheme)
            disc_star_units.append(grapheme)
            i += len(grapheme)

        return tr_ipa_units

    '''
    Consts at top
    NORMALIZATION = 5.0
    MAX_COST = 2.0
    BASE_PENALTY = 0.4
    '''
    def phonological_levenshtein_distance(str1, str2, debug=False):
        '''
        Docstring for phonological_levenshtein_distance
        
        :param str1: Description
        :param str2: Description
        :param debug: Description
        
        Returns dict:
        {"ld": phonological_levenshtein_dis, "matrix_list": matrix, "matrix": debug_matrix, "nld": norm_lev_distance, "lengths": (str1_len, str2_len), "max_len":  max length between two strings}
        Note: strings are compressed into phonomes (2 letters can equal 1 phonome; disc*)
        '''
        # get metadata for phonol strings
        ipa_split_1 = PHORCalc.two_char_disc_star_tokenize(str1)
        ipa_split_2 = PHORCalc.two_char_disc_star_tokenize(str2)

        # Convert both to disc star
        str1 = PHORCalc.two_char_disc_star_convert(str1)
        str2 = PHORCalc.two_char_disc_star_convert(str2)

        # Tokenize by grapheme cluster (handles combining marks)
        str1 = PHORCalc.ipa_tokens(str1)
        str2 = PHORCalc.ipa_tokens(str2)

        # Get the lengths of the input strings
        str1_len = len(str1)
        str2_len = len(str2)

        # cost constant (k)
        k = int(MAX_COST)  # should be 2 according to the description

        # Init two rows
        # row (0, 2, 4, 6, ...)
        prev_row = [i * k for i in range(str2_len + 1)]
        curr_row = [0] * (str2_len + 1)

        # store full matrix for debug/inspection
        matrix = [prev_row.copy()]

        for i in range(1, str1_len + 1):
            curr_row[0] = i * k

            for j in range(1, str2_len + 1):
                if str1[i - 1] == str2[j - 1]:
                    # Characters match, no operation needed
                    curr_row[j] = prev_row[j - 1]
                else:
                    # Choose the minimum cost operation
                    # insertion: (i, j-1) -> (i, j)
                    insert_cost = curr_row[j - 1] + k
                    
                    # deletion: (i-1, j) -> (i, j)
                    delete_cost = prev_row[j] + k

                    # substitution: (i-1, j-1) -> (i, j)
                    substitution_cost = prev_row[j - 1] + PHORCalc.phoneme_distance(str1[i - 1], str2[j - 1])

                    # Get the minimum cost operation
                    min_cost_operation = min(insert_cost, delete_cost, substitution_cost)

                    if debug:
                        print(f" costs (insert, delete, sub) {insert_cost, delete_cost, substitution_cost}")
                    
                    curr_row[j] = min_cost_operation

            # append a copy of the completed row to the matrix
            matrix.append(curr_row.copy())

            # Update prev_row with curr_row
            prev_row = curr_row.copy()

        # get matrix, nicely formated
        matrix_print = matrix_builder(matrix, str1, str2)

        # The final element in the last row contains the Levenshtein distance
        dist = curr_row[str2_len]
        if debug:
            print(matrix_print)
            print(f"LD [{str1}] and [{str2}] = {dist}")

        # ld = round(curr_row[str2_len], 1)
        ld = curr_row[str2_len]

        if debug:
            print(f"Phoneme distance between [{str1}] and [{str2}] = {dist}")

        max_len = str1_len if str1_len >= str2_len else str2_len
        nld = 1 - (ld / (max_len * 2))
        matrix_print_excel = matrix_print.replace("  ", "    ")

        print(ipa_split_1)
        print(ipa_split_2)

        print(matrix)
        print(matrix_print_excel)

        return {"ld": ld, "matrix": matrix_print_excel, "matrix_list": matrix, "nld": round(nld, 3), "lengths": (str1_len, str2_len), "max_len":  max_len, "source_units": ipa_split_1, "target_units": ipa_split_2}

    def phoneme_distance(s1, s2):
        '''
        Run character distance using PHOR tables.
        Compute minimal Euclidean distance across all feature combinations,
        normalize by NORMALIZATION, add BASE_PENALTY if needed based upon the penalties
        associated with the phonemes, and clamp to MAX_COST (2.0).
        Return the computed distance value, or 0.0 for identical symbols.

        :string s1: word from a language
        :string s2: word from another language
        '''
        missing_symbols = [
            (label, symbol)
            for label, symbol in (("source", s1), ("target", s2))
            if symbol not in PHORCalc.PHOR_TABLES
        ]
        if missing_symbols:
            details = "; ".join(
                f"{label} {ipa_symbol!r} ("
                f"{f'DISC* {symbol!r}; ' if ipa_symbol != symbol else ''}"
                f"{' '.join(f'U+{ord(character):04X}' for character in ipa_symbol)})"
                for label, symbol in missing_symbols
                for ipa_symbol in (PHORCalc.disc_star_symbol_to_ipa(symbol),)
            )
            raise ValueError(
                f"Unsupported PHOR IPA character(s): {details}. "
                "These character(s) are not supported by PHOR."
            )

        reps1 = PHORCalc.PHOR_TABLES[s1]
        reps2 = PHORCalc.PHOR_TABLES[s2]
        
        min_norm = float("inf")

        reps1, p1 = reps1
        reps2, p2 = reps2

        for i in range(len(reps1)):
            r1 = reps1[i]
            for j in range(len(reps2)):
                r2 = reps2[j]
                # compute differences in col and row
                col_diff = abs(r1["col"].value - r2["col"].value)
                row_diff = abs(r1["row"].value - r2["row"].value)

                # Euclidean distance in the (row, col) grid
                dist = math.hypot(col_diff, row_diff)        

                # normalize (dist / 5)
                dist = dist / NORMALIZATION

                # add penalties
                dist = dist + (p1.value + p2.value)

                # floor to MAX_COST (2.0)
                if dist > MAX_COST:
                    print("floored to max")
                    dist = MAX_COST

                # track minimum (if less than infinite)
                if dist < min_norm:
                    min_norm = dist

                # identical symbols -> distance 0
                if min_norm == float("inf"):
                    return 0.0

        # print(f"Phonome distance of {s1} - {s2}: {min_norm}")
        return min_norm

    # IMPLEMENT NLD
    def phonological_nld(s1, s2, debug=False):
        '''
        ipas NEED tranformed to phonome version BEFORE being used in this function
        returns:
        {"ld": phonological_levenshtein_dis, "matrix": debug_matrix, "nld": norm_lev_distance, "lengths": (str1_len, str2_len), "max_len":  max length between two strings}
        '''
        return PHORCalc.phonological_levenshtein_distance(s1, s2, debug)

    def orthographic_levenshtein_distance(str1, str2, debug=False):
        '''
        Returns dict:
        {"ld": ld, "matrix_list": matrix, "matrix": debug_matrix, "nld": norm_lev_distance, "lengths": (str1_len, str2_len), "max_len":  max length between two strings}
        '''
        # Get the lengths of the input strings
        str1_len = len(str1)
        str2_len = len(str2)

        # cost constant (k)
        k = 1

        # Init two rows
        prev_row = [i * k for i in range(str2_len + 1)]
        curr_row = [0] * (str2_len + 1)

        # store full matrix for debug/inspection
        matrix = [prev_row.copy()]

        for i in range(1, str1_len + 1):
            curr_row[0] = i * k

            for j in range(1, str2_len + 1):
                if str1[i - 1] == str2[j - 1]:
                    # Characters match, no operation needed
                    curr_row[j] = prev_row[j - 1]
                else:
                    # Choose the minimum cost operation
                    # insertion: (i, j-1) -> (i, j)
                    insert_cost = curr_row[j - 1] + k
                    
                    # deletion: (i-1, j) -> (i, j)
                    delete_cost = prev_row[j] + k

                    # substitution: (i-1, j-1) -> (i, j)
                    substitution_cost = prev_row[j - 1] + k

                    # Get the minimum cost operation
                    min_cost_operation = min(insert_cost, delete_cost, substitution_cost)

                    if debug:
                        print(f" costs (insert, delete, sub) {insert_cost, delete_cost, substitution_cost}")
                    
                    curr_row[j] = min_cost_operation

            # append a copy of the completed row to the matrix
            matrix.append(curr_row.copy())

            # Update prev_row with curr_row
            prev_row = curr_row.copy()

        
        # get matrix, nicely formated
        matrix_print = matrix_builder(matrix, str1, str2)

        # The final element in the last row contains the Levenshtein distance
        ld = curr_row[str2_len]
        if debug:
            print(matrix_print)
            print(f"LD [{str1}] and [{str2}] = {ld}")

        max_len = str1_len if str1_len >= str2_len else str2_len
        nld = 1 - (ld / max_len)
        matrix_print_excel = matrix_print.replace("  ", "    ")

        return {"ld": ld, "matrix": matrix_print_excel, "matrix_list": matrix, "nld": round(nld, 3), "lengths": (str1_len, str2_len), "max_len": max_len}
    
    def orthographic_nld(s1, s2, debug=False):
        '''
        Returns dict:
        {"ld": ld, "matrix_list": matrix, "matrix": debug_matrix, "nld": norm_lev_distance, "lengths": (str1_len, str2_len), "max_len":  max length between two strings}
        '''
        return PHORCalc.orthographic_levenshtein_distance(s1, s2, debug)


    def phonol_nld_to_ld(nld: float, max_str_len: int):
        '''
        PHOR_PhonoL_matrix_distance = NLD_phonoL_AmE_ES * (longer phoneme length) * 2
        '''
        return nld * max_str_len * 2

    # Phono similarity 
    def phonological_similarity(phono_nld, ortho_nld, debug=False):
        """
        The geometric mean of the individual orthographic and phonological NLD scores
        
        :string s1: word from a language
        :string s2: word from another language
        :boolean debug: enabler for print statements
        """
        geo_mean = statistics.geometric_mean([phono_nld+1, ortho_nld+1]) - 1
        if debug:
            print("Phonological Similiarty: ", geo_mean)
        return round(geo_mean, 3)