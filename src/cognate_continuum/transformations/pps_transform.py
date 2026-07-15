"""
backend.modules.transformations.pps_transform

PPS-specific normalization and feature extraction helpers.

The PPS calculator itself stays in calculations/pps_calc.py. This module is
responsible for turning raw IPA pair inputs into a deterministic feature bundle
that can be scored by the PPS formula.
"""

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
from ..constants.sets import (
    VOWELS,
    ENGLISH_MULTI_CHAR_VOWELS,
    SPANISH_MULTI_CHAR_VOWELS,
    MULTI_CHAR_VOWELS,
    MULTI_CHAR_CONSONANTS,
    TIE_BARS,
)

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
    consonant_changes: list["FeatureChange"] = field(default_factory=list)
    vowel_changes: list["FeatureChange"] = field(default_factory=list)

@dataclass
class AlignedSegment:
    left_token: Optional[str]
    right_token: Optional[str]
    left_role: Optional[str]
    right_role: Optional[str]
    left_index: Optional[int]
    right_index: Optional[int]

@dataclass
class FeatureChange:
    left_token: Optional[str]
    right_token: Optional[str]
    left_role: Optional[str]
    right_role: Optional[str]
    feature: str

class PPSTransform:
    """PPS-specific preprocessing helpers."""

    # Consonant substitutions considered "one feature" in this PPS slice.
    CSUBSAME_PAIRS = {
        frozenset(("p", "b")),
        frozenset(("f", "v")),
        frozenset(("ɹ", "r")),
        frozenset(("ϑ", "t")),
        frozenset(("ð", "d")),
        frozenset(("s", "z")),
        # frozenset(("ʃ", "ʒ")),
        # frozenset(("ɣ", "g")),
        # frozenset(("ɣ", "ɡ")),
        # frozenset(("k", "g")),
        # frozenset(("k", "ɡ")),
        frozenset(("t", "d")),
        frozenset(("θ", "t")), 
        frozenset(("ð", "d")), 
        frozenset(("t","tʃ",)),
        frozenset(("k", "x")),
        frozenset(("ɾ", "r")),
        frozenset(("b", "β")),
        frozenset(("m", "n")),
        frozenset(("t", "tʃ")),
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
        frozenset(("ə", "a")),
        frozenset(("ju", "u")),
        frozenset(("ʌ", "a")),
        frozenset(("eɪ", "ɛ")),
    }

    ENGLISH_ONSET_CLUSTERS = {
        ("b", "l"), ("b", "ɹ"), ("b", "r"),
        ("d", "ɹ"), ("d", "r"), ("d", "w"),
        ("f", "l"), ("f", "ɹ"), ("f", "r"),
        ("g", "l"), ("g", "ɹ"), ("g", "r"), ("g", "w"),
        ("k", "l"), ("k", "ɹ"), ("k", "r"), ("k", "w"),
        ("p", "l"), ("p", "ɹ"), ("p", "r"),
        ("s", "k"), ("s", "l"), ("s", "m"), ("s", "n"),
        ("s", "p"), ("s", "t"), ("s", "w"),
        ("ʃ", "ɹ"), ("ʃ", "r"),
        ("t", "ɹ"), ("t", "r"), ("t", "w"),
        ("θ", "ɹ"), ("θ", "r"),
        ("v", "ɹ"), ("v", "r"),
        ("s", "k", "ɹ"), ("s", "k", "r"), ("s", "k", "w"),
        ("s", "p", "l"), ("s", "p", "ɹ"), ("s", "p", "r"),
        ("s", "p", "w"), ("s", "t", "ɹ"), ("s", "t", "r"),
    }

    SPANISH_ONSET_CLUSTERS = {
        ("b", "l"), ("b", "ɾ"), ("b", "r"),
        ("d", "ɾ"), ("d", "r"),
        ("f", "l"), ("f", "ɾ"), ("f", "r"),
        ("g", "l"), ("g", "ɾ"), ("g", "r"),
        ("k", "l"), ("k", "ɾ"), ("k", "r"),
        ("p", "l"), ("p", "ɾ"), ("p", "r"),
        ("t", "ɾ"), ("t", "r"),
    }

    @staticmethod
    def _normalize_pair(ame_ipa: str | None, es_ipa: str | None) -> tuple[str, str]:
        """Canonicalize a cognate pair without losing stress markers."""
        return (
            PPSTransform.remove_tie_bars(HandleIPA.pps_ipa_strip(ame_ipa)),
            PPSTransform.remove_tie_bars(HandleIPA.pps_ipa_strip(es_ipa)),
        )

    @staticmethod
    def _multi_char_vowels_for_language(language: str | None = None) -> list[str]:
        normalized_language = (language or "").lower()
        if normalized_language in {"ame", "en", "eng", "english"}:
            return ENGLISH_MULTI_CHAR_VOWELS
        if normalized_language in {"es", "spa", "spanish"}:
            return SPANISH_MULTI_CHAR_VOWELS
        return MULTI_CHAR_VOWELS

    @staticmethod
    def _tokenize_ipa_with_vowels(
        ipa_text: str | None,
        multi_char_vowels: list[str],
    ) -> list[str]:
        if not ipa_text:
            return []

        multi_tokens = sorted(
            list(multi_char_vowels) + list(MULTI_CHAR_CONSONANTS),
            key=len,
            reverse=True,
        )

        boundary_chars = {"ˈ", "'", "ˌ", ".", " ", ",", "/", "[", "]", "(", ")", "ː", ":"}
        skip_chars = {"ˑ", "̃"}

        tokens: list[str] = []
        index = 0

        while index < len(ipa_text):
            character = ipa_text[index]

            if character in boundary_chars:
                index += 1
                continue

            if character in skip_chars or unicodedata.category(character) in {"Cf", "Mn"}:
                index += 1
                continue

            matched = None
            for token in multi_tokens:
                if ipa_text.startswith(token, index):
                    matched = token
                    break

            if matched is not None:
                tokens.append(matched)
                index += len(matched)
            else:
                tokens.append(character)
                index += 1

        return tokens

    @staticmethod
    def tokenize_ipa(ipa_text: str | None, language: str | None = None) -> list[str]:
        """Tokenize a PPS-normalized IPA string into vowel/consonant segments."""
        cleaned = HandleIPA.pps_ipa_strip(ipa_text)
        return PPSTransform._tokenize_ipa_with_vowels(
            cleaned,
            PPSTransform._multi_char_vowels_for_language(language),
        )

    @staticmethod
    def is_vowel(segment: str | None) -> bool:
        return HandleIPA.is_vowel(segment)

    @staticmethod
    def is_consonant(segment: str | None) -> bool:
        return HandleIPA.is_consonant(segment)

    @staticmethod
    def vowels_are_similar(left: str, right: str) -> bool:
        return frozenset((left, right)) in PPSTransform.VSUBSAME_PAIRS

    @staticmethod
    def consonants_are_similar(left: str, right: str) -> bool:
        return frozenset((left, right)) in PPSTransform.CSUBSAME_PAIRS
    
    @staticmethod
    def remove_tie_bars(value: str) -> str:
        for tie_bar in TIE_BARS:
            value = value.replace(tie_bar, "")
        return value

    @staticmethod
    def alignment_substitution_cost(left: str, right: str) -> int:
        """Cost token substitutions so alignments prefer same sound classes."""
        if left == right:
            return 0
        if PPSTransform.is_vowel(left) and PPSTransform.is_vowel(right):
            return 0 if PPSTransform.vowels_are_similar(left, right) else 1
        if PPSTransform.is_consonant(left) and PPSTransform.is_consonant(right):
            return 0 if PPSTransform.consonants_are_similar(left, right) else 1
        return 3

    @staticmethod
    def _onset_cluster_allowed(tokens: list[str], language: str | None = None) -> bool:
        if not tokens:
            return False
        if len(tokens) == 1:
            return PPSTransform.is_consonant(tokens[0])

        normalized_language = (language or "").lower()
        cluster = tuple(tokens)
        if normalized_language in {"ame", "en", "eng", "english"}:
            return cluster in PPSTransform.ENGLISH_ONSET_CLUSTERS
        if normalized_language in {"es", "spa", "spanish"}:
            return cluster in PPSTransform.SPANISH_ONSET_CLUSTERS
        return (
            cluster in PPSTransform.ENGLISH_ONSET_CLUSTERS
            or cluster in PPSTransform.SPANISH_ONSET_CLUSTERS
        )

    @staticmethod
    def _onset_start_for_cluster(
        tokens: list[str],
        cluster_indices: list[int],
        language: str | None = None,
    ) -> int:
        for offset in range(len(cluster_indices)):
            onset_tokens = [tokens[index] for index in cluster_indices[offset:]]
            if PPSTransform._onset_cluster_allowed(onset_tokens, language):
                return cluster_indices[offset]
        return cluster_indices[-1]

    @staticmethod
    def tag_roles(tokens: list[str], language: str | None = None) -> list[str]:
        """
        Heuristic role tagger:
          - vowels -> nucleus
          - consonants before the first nucleus -> onset
          - intervocalic consonants split by a maximum-onset heuristic
          - consonants after the final nucleus -> coda
        """
        nucleus_indices = [
            index
            for index, token in enumerate(tokens)
            if PPSTransform.is_vowel(token)
        ]

        if not nucleus_indices:
            return ["onset" for _token in tokens]

        roles = ["coda"] * len(tokens)
        for index in nucleus_indices:
            roles[index] = "nucleus"

        for index in range(nucleus_indices[0]):
            if PPSTransform.is_consonant(tokens[index]):
                roles[index] = "onset"

        for left_nucleus, right_nucleus in zip(nucleus_indices, nucleus_indices[1:]):
            cluster_indices = [
                index
                for index in range(left_nucleus + 1, right_nucleus)
                if PPSTransform.is_consonant(tokens[index])
            ]
            if not cluster_indices:
                continue

            onset_start = PPSTransform._onset_start_for_cluster(
                tokens,
                cluster_indices,
                language,
            )
            for index in cluster_indices:
                roles[index] = "onset" if index >= onset_start else "coda"

        return roles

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
        return [
            (segment.left_token, segment.right_token)
            for segment in PPSTransform.align_segments_with_roles(left, right)
        ]

    @staticmethod
    def align_segments_with_roles(
        left_tokens: list[str],
        right_tokens: list[str],
        left_language: str | None = "ame",
        right_language: str | None = "es",
    ) -> list[AlignedSegment]:
        """
        Global alignment over tokens, then attach onset/nucleus/coda roles
        from the original token positions.
        """
        left_roles = PPSTransform.tag_roles(left_tokens, left_language)
        right_roles = PPSTransform.tag_roles(right_tokens, right_language)

        n = len(left_tokens)
        m = len(right_tokens)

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
                left_tok = left_tokens[i - 1]
                right_tok = right_tokens[j - 1]
                substitution_cost = PPSTransform.alignment_substitution_cost(left_tok, right_tok)

                diag = dp[i - 1][j - 1] + substitution_cost
                delete = dp[i - 1][j] + 1
                insert = dp[i][j - 1] + 1

                best = min(diag, delete, insert)
                dp[i][j] = best

                if best == diag:
                    back[i][j] = "M" if substitution_cost == 0 else "S"
                elif best == delete:
                    back[i][j] = "D"
                else:
                    back[i][j] = "I"

        raw: list[tuple[Optional[str], Optional[str], Optional[int], Optional[int]]] = []
        i, j = n, m

        while i > 0 or j > 0:
            op = back[i][j]

            if op in {"M", "S"}:
                raw.append((left_tokens[i - 1], right_tokens[j - 1], i - 1, j - 1))
                i -= 1
                j -= 1
            elif op == "D":
                raw.append((left_tokens[i - 1], None, i - 1, None))
                i -= 1
            elif op == "I":
                raw.append((None, right_tokens[j - 1], None, j - 1))
                j -= 1
            else:
                break

        raw.reverse()
        aligned: list[AlignedSegment] = []
        for left_token, right_token, left_index, right_index in raw:
            left_role = left_roles[left_index] if left_index is not None else None
            right_role = right_roles[right_index] if right_index is not None else None
            aligned.append(
                AlignedSegment(
                    left_token=left_token,
                    right_token=right_token,
                    left_role=left_role,
                    right_role=right_role,
                    left_index=left_index,
                    right_index=right_index,
                )
            )

        return aligned

    @staticmethod
    def _comparison_form(ipa_text: str) -> str:
        cleaned = ipa_text.replace("ˈ", "").replace("'", "").replace("ˌ", "")
        cleaned = cleaned.replace("r", "ɹ")
        return cleaned

    @staticmethod
    def _stress_nucleus_index(ipa_text: str) -> int | None:
        stress_markers = ("ˈ", "'")

        stress_index = None
        for marker in stress_markers:
            position = ipa_text.find(marker)
            if position != -1:
                stress_index = position
                break

        if stress_index is None:
            return None

        count = 0
        previous_was_vowel = False
        for character in ipa_text[:stress_index]:
            if character in VOWELS:
                if not previous_was_vowel:
                    count += 1
                previous_was_vowel = True
            else:
                previous_was_vowel = False

        return count

    @staticmethod
    def _extract_stress_change(ame_ipa: str | None, es_ipa: str | None) -> int:
        ame_clean, es_clean = PPSTransform._normalize_pair(ame_ipa, es_ipa)
        return 1 if PPSTransform._stress_nucleus_index(ame_clean) != PPSTransform._stress_nucleus_index(es_clean) else 0

    @staticmethod
    def _syllable_count(ipa_text: str, language: str | None = None) -> int | None:
        if not ipa_text:
            return None

        vowels = VOWELS
        multi_char_vowels = PPSTransform._multi_char_vowels_for_language(language)
        boundary = {"ˈ", "'", "ˌ", ".", " ", ",", "/", "[", "]", "(", ")", "ː", ":"}
        skip_non_boundary = {"ˑ", "̃"}

        count = 0
        previous_was_vowel = False
        index = 0
        while index < len(ipa_text):
            character = ipa_text[index]

            if character in boundary:
                previous_was_vowel = False
                index += 1
                continue

            if character in skip_non_boundary or unicodedata.category(character) in {"Cf", "Mn"}:
                index += 1
                continue

            matched_multi = None
            for token in multi_char_vowels:
                if ipa_text.startswith(token, index):
                    matched_multi = token
                    break

            if matched_multi is not None:
                if not previous_was_vowel:
                    count += 1
                previous_was_vowel = True
                index += len(matched_multi)
                continue

            if character in vowels:
                if not previous_was_vowel:
                    count += 1
                previous_was_vowel = True
            else:
                previous_was_vowel = False

            index += 1

        return count

    @staticmethod
    def _extract_syllable_change(ame_ipa: str | None, es_ipa: str | None) -> int:
        ame_clean, es_clean = PPSTransform._normalize_pair(ame_ipa, es_ipa)
        return 1 if PPSTransform._syllable_count(ame_clean, "ame") != PPSTransform._syllable_count(es_clean, "es") else 0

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

        ame_clean, es_clean = PPSTransform._normalize_pair(ame_ipa, es_ipa)
        ame_tokens = PPSTransform.tokenize_ipa(ame_clean, "ame")
        es_tokens = PPSTransform.tokenize_ipa(es_clean, "es")

        alignment = PPSTransform.align_segments_with_roles(ame_tokens, es_tokens)

        feats = FeatureCounts()
        labels = PPSTransform.extract_labels(ame_ipa, es_ipa)

        def count_consonant_role(role: Optional[str]) -> None:
            if role == "onset":
                feats.cons += 1
            elif role == "coda":
                feats.ccoda += 1

        def feature_change(cell: AlignedSegment, feature: str) -> FeatureChange:
            return FeatureChange(
                left_token=cell.left_token,
                right_token=cell.right_token,
                left_role=cell.left_role,
                right_role=cell.right_role,
                feature=feature,
            )

        for cell in alignment:
            left = cell.left_token
            right = cell.right_token

            # No change
            if left == right:
                continue

            # Deletion
            if left is not None and right is None:
                if PPSTransform.is_vowel(left):
                    feats.vad += 1
                    feats.vad_pairs.append((left, None))
                    feats.vowel_changes.append(feature_change(cell, "VAD"))
                elif PPSTransform.is_consonant(left):
                    feats.cad += 1
                    feats.cad_pairs.append((left, None))
                    feats.consonant_changes.append(feature_change(cell, "CAD"))
                    count_consonant_role(cell.left_role)
                continue

            # Insertion
            if left is None and right is not None:
                if PPSTransform.is_vowel(right):
                    feats.vad += 1
                    feats.vad_pairs.append((None, right))
                    feats.vowel_changes.append(feature_change(cell, "VAD"))
                elif PPSTransform.is_consonant(right):
                    feats.cad += 1
                    feats.cad_pairs.append((None, right))
                    feats.consonant_changes.append(feature_change(cell, "CAD"))
                    count_consonant_role(cell.right_role)
                continue

            # Substitution
            if left is not None and right is not None:
                if PPSTransform.is_vowel(left) and PPSTransform.is_vowel(right):
                    if PPSTransform.vowels_are_similar(left, right):
                        feats.vsubsame += 1
                        feats.vowel_changes.append(feature_change(cell, "VSubSame"))
                    else:
                        feats.vsubdiff += 1
                        feats.vowel_changes.append(feature_change(cell, "VSubDiff"))
                elif PPSTransform.is_consonant(left) and PPSTransform.is_consonant(right):
                    if PPSTransform.consonants_are_similar(left, right):
                        feats.csubsame += 1
                        feats.csubsame_pairs.append((left, right))
                        feats.consonant_changes.append(feature_change(cell, "CSubSame"))
                    else:
                        feats.csubdiff += 1
                        feats.csubdiff_pairs.append((left, right))
                        feats.consonant_changes.append(feature_change(cell, "CSubDiff"))
                    count_consonant_role(cell.left_role)
                else:
                    # Cross-class change: vowel <-> consonant
                    # add to VAD score
                    feats.vad += 1
                    feats.vowel_changes.append(feature_change(cell, "VAD"))
                continue

        return {
            "CAD": feats.cad,
            "VAD": feats.vad,
            "CSubSame": feats.csubsame,
            "CSubDiff": feats.csubdiff,
            "VSubSame": feats.vsubsame,
            "VSubDiff": feats.vsubdiff,
            "Cons": feats.cons,
            "COns": feats.cons,
            "CCoda": feats.ccoda,
            "StrC": labels["StrC"],
            "SyllC": labels["SyllC"],
            "LOoC": labels["LOoC"],
            "debug": feats,
            "alignment": alignment,
            "consonant_changes": feats.consonant_changes,
            "vowel_changes": feats.vowel_changes,
        }

    @staticmethod
    def extract_feature_bundle(ame_ipa: str | None, es_ipa: str | None) -> dict:
        """
        Return PPS features using the calculator/backend field names.

        extract_features() is the richer extraction surface. This method is the
        compatibility bridge for PPS.predict/analyze and dashboard callers.
        """
        features = PPSTransform.extract_features(ame_ipa, es_ipa)
        if not features:
            return {}

        locc = features["LOoC"]
        return {
            "StrC": features["StrC"],
            "SyllC": features["SyllC"],
            "LocC": locc,
            "LOoC": locc,
            "LocC_onset": 1 if locc == "onset" else 0,
            "CAD": features["CAD"],
            "CSubSame": features["CSubSame"],
            "CSubDiff": features["CSubDiff"],
            "Cons": features["Cons"],
            "COns": features["COns"],
            "CCoda": features["CCoda"],
            "VAD": features["VAD"],
            "VSubSame": features["VSubSame"],
            "VSubDiff": features["VSubDiff"],
        }

    @staticmethod
    def extract_feature_details(
        ame_ipa: str | None,
        es_ipa: str | None,
        features: dict | None = None,
    ) -> dict[str, str]:
        """Return compact worked traces for backend/frontend PPS details."""
        ame_clean, es_clean = PPSTransform._normalize_pair(ame_ipa, es_ipa)
        extracted = PPSTransform.extract_features(ame_ipa, es_ipa)
        if not extracted:
            return {}

        alignment: list[AlignedSegment] = extracted["alignment"]

        def sequence(values: list[str]) -> str:
            return "[" + ", ".join(values) + "]"

        def tagged_sequence(tokens: list[str], roles: list[str]) -> str:
            return sequence([
                f"{token}/{role}"
                for token, role in zip(tokens, roles)
            ])

        def cell_text(cell: AlignedSegment) -> str:
            left = cell.left_token if cell.left_token is not None else "_"
            right = cell.right_token if cell.right_token is not None else "_"
            left_role = cell.left_role if cell.left_role is not None else "_"
            right_role = cell.right_role if cell.right_role is not None else "_"
            # Indexes are useful for debugging duplicate-token alignment, but
            # too noisy for the standard trace.
            # left_index = cell.left_index if cell.left_index is not None else "_"
            # right_index = cell.right_index if cell.right_index is not None else "_"
            return f"{left}->{right} ({left_role}->{right_role})"

        def feature_change_text(change: FeatureChange) -> str:
            left = change.left_token if change.left_token is not None else "_"
            right = change.right_token if change.right_token is not None else "_"
            left_role = change.left_role if change.left_role is not None else "_"
            right_role = change.right_role if change.right_role is not None else "_"
            return f"{left}->{right} ({left_role}->{right_role}; {change.feature})"

        def joined_cells(cells: list[AlignedSegment]) -> str:
            if not cells:
                return "none"
            return "; ".join(cell_text(cell) for cell in cells)

        def joined_feature_changes(changes: list[FeatureChange]) -> str:
            if not changes:
                return "none"
            return "; ".join(feature_change_text(change) for change in changes)

        ame_tokens = PPSTransform.tokenize_ipa(ame_clean, "ame")
        es_tokens = PPSTransform.tokenize_ipa(es_clean, "es")
        ame_roles = PPSTransform.tag_roles(ame_tokens, "ame")
        es_roles = PPSTransform.tag_roles(es_tokens, "es")
        consonant_changes: list[FeatureChange] = extracted["consonant_changes"]
        vowel_changes: list[FeatureChange] = extracted["vowel_changes"]

        return {
            "normalized_forms": (
                f"AME normalized={ame_clean}; ES normalized={es_clean}; "
                f"AME tokens={sequence(ame_tokens)}; ES tokens={sequence(es_tokens)}; "
                f"AME tagged={tagged_sequence(ame_tokens, ame_roles)}; "
                f"ES tagged={tagged_sequence(es_tokens, es_roles)}."
            ),
            "alignment_trace": (
                f"Aligned cells={joined_cells(alignment)}"
            ),
            "consonant_trace": (
                f"Changed consonant cells={joined_feature_changes(consonant_changes)}"
            ),
            "vowel_trace": (
                f"Changed vowel cells={joined_feature_changes(vowel_changes)}"
            )
        }
