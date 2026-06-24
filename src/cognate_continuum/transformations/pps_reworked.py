"""
"LocC_onset"
"CAD" + "CSubDiff"
"CCoda"
"VAD" +"VSubDiff" +"VSubSame"
"""

import unicodedata
from typing import Optional
from dataclasses import dataclass, field
from .handle_ipa import HandleIPA
from ..constants.sets import VOWELS, MULTI_CHAR_VOWELS, MULTI_CHAR_CONSONANTS

@dataclass
class FeatureCounts:
    csubsame: int = 0
    csubdiff: int = 0
    cad: int = 0
    vad: int = 0
    vsubsame: int = 0
    vsubdiff: int = 0
    cons: int = 0
    ccoda: int = 0

    # Optional debug tracks
    csubsame_pairs: list[tuple[str, str]] = field(default_factory=list)
    csubdiff_pairs: list[tuple[str, str]] = field(default_factory=list)
    cad_pairs: list[tuple[Optional[str], Optional[str]]] = field(default_factory=list)
    vad_pairs: list[tuple[Optional[str], Optional[str]]] = field(default_factory=list)

class PPSTransform:
    """PPS-specific preprocessing helpers."""

    # Consonant substitutions considered "one feature" in this PPS slice.
    CSUBSAME_PAIRS = {
        frozenset(("p", "b")),
        frozenset(("b", "β")),
        frozenset(("β", "v")),
        frozenset(("f", "v")),
        frozenset(("ɹ", "r")),
        frozenset(("ϑ", "t")),
        frozenset(("ð", "d")),
        frozenset(("s", "z")),
        frozenset(("ʃ", "ʒ")),
        frozenset(("ɣ", "g")),
        frozenset(("ɣ", "ɡ")),
        frozenset(("k", "g")),
        frozenset(("k", "ɡ")),
    }

    VSUBSAME_PAIRS = {
        frozenset(("i", "ɪ")),
        frozenset(("e", "ɛ")),
        frozenset(("o", "ɔ")),
        frozenset(("æ", "a")),
        frozenset(("æ", "ɑ")),
        frozenset(("a", "ɑ")),
        frozenset(("ə", "ʌ")),
        frozenset(("ʊ", "u")),
    }

    @staticmethod
    def _normalize_pair(ame_ipa: str | None, es_ipa: str | None) -> tuple[str, str]:
        """Canonicalize a cognate pair without losing stress markers."""
        return (
            HandleIPA.pps_ipa_strip(ame_ipa),
            HandleIPA.pps_ipa_strip(es_ipa),
        )

    @staticmethod
    def align_segments(left: list[str], right: list[str]) -> list[tuple[Optional[str], Optional[str]]]:
        """
        Return a global alignment of two segment lists.

        Output is a list of pairs:
            ('e', 'e')
            ('n', 'n')
            ('t', 't')
            ('ɛ', None)
            ('ɹ', 'r')

        Gaps are represented with None.
        """
        n = len(left)
        m = len(right)

        # Internal DP table only used to choose the alignment.
        dp = [[0] * (m + 1) for _ in range(n + 1)]
        back = [[None] * (m + 1) for _ in range(n + 1)]

        for i in range(1, n + 1):
            dp[i][0] = i
            back[i][0] = "D"
        for j in range(1, m + 1):
            dp[0][j] = j
            back[0][j] = "I"

        for i in range(1, n + 1):
            for j in range(1, m + 1):
                same = left[i - 1] == right[j - 1]

                diag = dp[i - 1][j - 1] + (0 if same else 1)
                delete = dp[i - 1][j] + 1
                insert = dp[i][j - 1] + 1

                best = min(diag, delete, insert)
                dp[i][j] = best

                if best == diag:
                    back[i][j] = "M" if same else "S"
                elif best == delete:
                    back[i][j] = "D"
                else:
                    back[i][j] = "I"

        aligned: list[tuple[Optional[str], Optional[str]]] = []
        i, j = n, m

        while i > 0 or j > 0:
            op = back[i][j]

            if op in {"M", "S"}:
                aligned.append((left[i - 1], right[j - 1]))
                i -= 1
                j -= 1
            elif op == "D":
                aligned.append((left[i - 1], None))
                i -= 1
            elif op == "I":
                aligned.append((None, right[j - 1]))
                j -= 1
            else:
                break

        aligned.reverse()
        return aligned

    @staticmethod
    def _comparison_chars(ipa_text: str) -> list[str]:
        return [character for character in ipa_text if character not in {".", " ", ","}]

    @staticmethod
    def _common_prefix_len(left: list[str], right: list[str]) -> int:
        """
        to determine coda
        """
        limit = min(len(left), len(right))
        for index in range(limit):
            if left[index] != right[index]:
                return index
        return limit

    @staticmethod
    def _common_suffix_len(left: list[str], right: list[str]) -> int:
        """
        to determine 
        """
        left_index = len(left) - 1
        right_index = len(right) - 1
        count = 0
        while left_index >= 0 and right_index >= 0 and left[left_index] == right[right_index]:
            count += 1
            left_index -= 1
            right_index -= 1
        return count

    @staticmethod
    def _extract_location_of_change(ame_ipa: str | None, es_ipa: str | None) -> str:
        """
        Classify location of syllable change: none, onset, medial, or coda. (LocC)

        Deterministic heuristic based on shared prefix/suffix structure.
        """
        ame_clean, es_clean = PPSTransform._normalize_pair(ame_ipa, es_ipa)
        ame_comp = PPSTransform._comparison_form(ame_clean)
        es_comp = PPSTransform._comparison_form(es_clean)

        if ame_comp == es_comp:
            return "none" # A

        # Always use character-level comparison for reliability
        ame_chars = PPSTransform._comparison_chars(ame_comp)
        es_chars = PPSTransform._comparison_chars(es_comp)
        prefix = PPSTransform._common_prefix_len(ame_chars, es_chars)
        suffix = PPSTransform._common_suffix_len(ame_chars, es_chars)

        # Priority: check suffix first (no suffix = coda change)
        # Then prefix (no prefix = onset change)
        # Both present = medial change
        if suffix == 0:
            return "coda" # D
        elif prefix == 0:
            return "onset" # B
        else:
            return "medial" # C
        
    @staticmethod
    def extract_labels(ame_ipa: str | None, es_ipa: str | None) -> dict:
        StrC = PPSTransform._extract_stress_change(ame_ipa, es_ipa)
        SyllC = PPSTransform._extract_syllable_change(ame_ipa, es_ipa)
        LOoC = PPSTransform._extract_location_of_change(ame_ipa, es_ipa)
        return {
            "StrC": StrC,
            "SyllC": SyllC,
            "LOoC": LOoC,
        }

    @staticmethod
    def extract_features(ame_ipa: str | None, es_ipa: str | None) -> dict:
        """
        Extract PPS features from aligned IPA forms.
        """
        if not ame_ipa or not es_ipa:
            return {}

        ame_tokens = PPSTransform.tokenize_ipa(ame_ipa)
        es_tokens = PPSTransform.tokenize_ipa(es_ipa)

        alignment = PPSTransform.align_segments(ame_tokens, es_tokens)

        feats = FeatureCounts()
        labels = PPSTransform.extract_labels(ame_ipa, es_ipa)

        for left, right, onset in alignment:
            # No change
            if left == right:
                continue

            # Deletion
            if left is not None and right is None:
                if HandleIPA.is_vowel(left):
                    feats.vad += 1
                    feats.vad_pairs.append((left, None))
                else:
                    feats.cad += 1
                    feats.cad_pairs.append((left, None))
                    if labels.LOoC == "onset":
                        feats.cons = feats.cons+1
                    elif labels.LOoC == "coda":
                        feats.ccoda = feats.ccoda+1
                continue

            # Insertion
            if left is None and right is not None:
                if HandleIPA.is_vowel(right):
                    feats.vad += 1
                    feats.vad_pairs.append((None, right))
                else:
                    feats.cad += 1
                    feats.cad_pairs.append((None, right))
                    if labels.LOoC == "onset":
                        feats.cons = feats.cons+1
                    elif labels.LOoC == "coda":
                        feats.ccoda = feats.ccoda+1
                continue

            # Substitution
            if left is not None and right is not None:
                if HandleIPA.is_vowel(left) and HandleIPA.is_vowel(right):
                    if PPSTransform.vowels_are_similar(left, right):
                        feats.vsubsame += 1
                    else:
                        feats.vsubdiff += 1
                elif HandleIPA.is_consonant(left) and HandleIPA.is_consonant(right):
                    if PPSTransform.consonants_are_similar(left, right):
                        feats.csubsame += 1
                        feats.csubsame_pairs.append((left, right))
                        if labels.LOoC == "onset":
                            feats.cons = feats.cons+1
                        elif labels.LOoC == "coda":
                            feats.ccoda = feats.ccoda+1
                    else:
                        feats.csubdiff += 1
                        feats.csubdiff_pairs.append((left, right))
                        if labels.LOoC == "onset":
                            feats.cons = feats.cons+1
                        elif labels.LOoC == "coda":
                            feats.ccoda = feats.ccoda+1
                else:
                    # Cross-class change: vowel <-> consonant
                    # add to VAD score
                    feats.vad += 1
                continue

        return {
            "CAD": feats.cad,
            "VAD": feats.vad,
            "CSubSame": feats.csubsame,
            "CSubDiff": feats.csubdiff,
            "VSubSame": feats.vsubsame,
            "VSubDiff": feats.vsubdiff,
            "Cons": feats.cons,
            "CCoda": feats.ccoda,
            "StrC": labels.StrC,
            "SyllC": labels.SyllC,
            "LOoC": labels.LOoC,
            "debug": feats,
            "alignment": alignment,
        }