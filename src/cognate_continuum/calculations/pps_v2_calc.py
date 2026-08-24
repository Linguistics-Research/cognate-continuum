"""
We are counting based off subs, we are then CHECKING and INCREMENTING PER SUB 

* Consonants 3 feats: voicing (column pairs), place (columns), manner (row)
* Vowels 3 feats (4 when tenseness is considered): 
* Dipthongs to other: 
* Change in between the 3 difference: 
"""

import unicodedata
from typing import Optional
from dataclasses import dataclass, field
from ..transformations.handle_ipa import HandleIPA
from ..constants.sets import (
    VOWELS,
    ENGLISH_MULTI_CHAR_VOWELS,
    SPANISH_MULTI_CHAR_VOWELS,
    MULTI_CHAR_VOWELS,
    MULTI_CHAR_CONSONANTS,
    TIE_BARS,
)
from ..constants.pps_v2_tables import (
    PULMONIC_CONSONANTS,
    PULMONIC_VOWELS,
    SIMILAR_TOKENS,
)

class PPS_v2:
    @dataclass
    class AlignedSegment:
        left_token: Optional[str]
        right_token: Optional[str]
        left_index: Optional[int]
        right_index: Optional[int]

    @dataclass
    class FeatureChange:
        left_token: Optional[str]
        right_token: Optional[str]
        left_role: Optional[str]
        right_role: Optional[str]
        feature: str

    @staticmethod
    def _normalize_pair(ame_ipa: str | None, es_ipa: str | None) -> tuple[str, str]:
        """Canonicalize a cognate pair without losing stress markers."""
        return (
            PPS_v2.remove_tie_bars(HandleIPA.pps_ipa_strip(ame_ipa)),
            PPS_v2.remove_tie_bars(HandleIPA.pps_ipa_strip(es_ipa)),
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
    def _tokenize_ipa(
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
        return PPS_v2._tokenize_ipa(
            cleaned,
            PPS_v2._multi_char_vowels_for_language(language),
        )

    @staticmethod
    def is_vowel(segment: str | None) -> bool:
        return HandleIPA.is_vowel(segment)

    @staticmethod
    def is_consonant(segment: str | None) -> bool:
        return HandleIPA.is_consonant(segment)

    # @staticmethod
    # def vowels_are_similar(left: str, right: str) -> bool:
    #     return frozenset((left, right)) in _some_set

    # @staticmethod
    # def consonants_are_similar(left: str, right: str) -> bool:
    #     return frozenset((left, right)) in _some_set
    
    @staticmethod
    def remove_tie_bars(value: str) -> str:
        for tie_bar in TIE_BARS:
            value = value.replace(tie_bar, "")
        return value

    @staticmethod
    def alignment_substitution_cost(left: str, right: str) -> int:
        """Cost token substitutions so alignments prefer same sound classes."""
        if left == right:
            if PPS_v2.is_consonant(left) and PPS_v2.is_consonant(right):
                return 0
            else:
                return 1
        if frozenset([left, right]) in SIMILAR_TOKENS:
            return 1.2
        if PPS_v2.is_consonant(left) and PPS_v2.is_consonant(right):
            return 1.4
        if PPS_v2.is_vowel(left) and PPS_v2.is_vowel(right):
            return 1.8
        return 2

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
                left_tok = left[i - 1]
                right_tok = right[j - 1]
                substitution_cost = PPS_v2.alignment_substitution_cost(left_tok, right_tok)
                # cost to align/match/substitute
                diag = dp[i - 1][j - 1] + substitution_cost
                delete = dp[i - 1][j] + 1
                insert = dp[i][j - 1] + 1

                best = min(diag, delete, insert)
                dp[i][j] = best

                if best == diag:
                    # substitution_cost == 0 means exact match
                    back[i][j] = "S" if substitution_cost == 0 else "M"
                elif best == delete:
                    back[i][j] = "D"
                else:
                    back[i][j] = "I"

        aligned: list[tuple[Optional[str], Optional[str]]] = []
        i, j = n, m

        # Walk backwards through the DP matrix to reconstruct the best alignment path from end -> start
        while i > 0 or j > 0:
            op = back[i][j]

            if op in {"M", "S"}:
                # Diagonal move: pair one token from each side.
                aligned.append((left[i - 1], right[j - 1]))
                i -= 1
                j -= 1
            elif op == "D":
                # Up move: delete token from left side (gap on right).
                aligned.append((left[i - 1], None))
                i -= 1
            elif op == "I":
                # Left move: insert token from right side (gap on left).
                aligned.append((None, right[j - 1]))
                j -= 1
            else:
                break

        aligned.reverse()
        return aligned

    @staticmethod
    def _preset_pair(ame_ipa: str | None, es_ipa: str | None):
        # tokenize
        ame_tok = PPS_v2.tokenize_ipa(ame_ipa, "ame")
        es_tok = PPS_v2.tokenize_ipa(es_ipa, "es")
        # align tokenized segments
        aligned = PPS_v2.align_segments(ame_tok, es_tok)
        return aligned

    @dataclass
    class pps_v2_feats:
        cons_voicing_matches: int = 0
        cons_place_matches: int = 0
        cons_manner_matches: int = 0
        vow_roundness_matches: int = 0
        vow_backness_matches: int = 0 
        vow_openness_matches: int = 0
        vow_tense_matches: int = 0
        cons_voicing_diff: int = 0
        cons_place_diff: int = 0
        cons_manner_diff: int = 0
        vow_roundness_diff: int = 0
        vow_backness_diff: int = 0 
        vow_openness_diff: int = 0
        vow_tense_diff: int = 0
        diphthongs_to_monothong: int = 0
        double_diphthongs: int = 0
        deletion_or_addition: int = 0

    @dataclass
    class pps_v2_feats_result:
        total_feats: PPS_v2.pps_v2_feats
        split_feats: list[PPS_v2.pps_v2_feats]
        norm_ame_ipa: str
        norm_es_ipa: str
        alignment: list[tuple[str | None, str | None]]
        model_output: int | None = None



    # * Consonants 3 feats: voicing (column pairs), place (columns), manner (row):
    #     * 3 categories
    # * Vowels 4 feats (roundness, place, manner, tense): 
    #     * 4 categories
    # * Diphthongs to monothong (vowel): 
    #     * 1 category
    # * Diphthongs or monothong to non-vowel
    #     * Deletion / addition
    @staticmethod
    def pps_feat_extract(ame_ipa: str | None, es_ipa: str | None):
        """
        Pull feats from ame and es words to prep for modeling
        * Consonants 3 feats: voicing (column pairs), place (columns), manner (row):
            * 3 categories (x2 for match vs difference)
        * Vowels 4 feats (roundness, place, manner, tense): 
            * 4 categories (x2 for match vs difference)
        * Diphthong vowel 2 feats: 
            * 2 categories
        * Vowel to non-vowel
            * Deletion / addition
        """
        # setup 
        ame_ipa_norm, es_ipa_norm = PPS_v2._normalize_pair(ame_ipa, es_ipa)
        alignment = PPS_v2._preset_pair(ame_ipa_norm, es_ipa_norm)
        feats_count = PPS_v2.pps_v2_feats()
        token_feat_counts: list[PPS_v2.pps_v2_feats] = []
        # compare tokens
        for ame_tok, es_tok in alignment:
            token_count = PPS_v2.pps_v2_feats()
            token_feat_counts.append(token_count)
            # check for monothong
            ame_monothong_data = PULMONIC_VOWELS.get(ame_tok)
            es_monothong_data = PULMONIC_VOWELS.get(es_tok)
            # tables store lists of possible entries; unwrap singletons to dict
            if isinstance(ame_monothong_data, list) and ame_monothong_data:
                ame_monothong_data = ame_monothong_data[0]
            if isinstance(es_monothong_data, list) and es_monothong_data:
                es_monothong_data = es_monothong_data[0]
            if ame_monothong_data is not None and es_monothong_data is not None:
                # compare feats
                equal_openness = ame_monothong_data.get("openness") == es_monothong_data.get("openness")
                equal_backness = ame_monothong_data.get("backness") == es_monothong_data.get("backness")
                equal_roundness = ame_monothong_data.get("round") == es_monothong_data.get("round")
                equal_tense = ame_monothong_data.get("tense") == es_monothong_data.get("tense")
                
                if equal_openness:
                    feats_count.vow_openness_matches += 1
                    token_count.vow_openness_matches += 1
                else:
                    feats_count.vow_openness_diff += 1
                    token_count.vow_openness_diff += 1

                if equal_backness:
                    feats_count.vow_backness_matches += 1
                    token_count.vow_backness_matches += 1
                else:
                    feats_count.vow_backness_diff += 1
                    token_count.vow_backness_diff += 1 

                if equal_roundness:
                    feats_count.vow_roundness_matches += 1
                    token_count.vow_roundness_matches += 1
                else:
                    feats_count.vow_roundness_diff += 1
                    token_count.vow_roundness_diff += 1

                if equal_tense:
                    feats_count.vow_tense_matches += 1
                    token_count.vow_tense_matches += 1
                else:
                    feats_count.vow_tense_diff += 1
                    token_count.vow_tense_diff += 1
                continue
            # check for vowel in general
            es_is_vowel = PPS_v2.is_vowel(es_tok)
            ame_is_vowel = PPS_v2.is_vowel(ame_tok)
            # if one side is vowel and the other is not, count as addition/deletion
            if ame_is_vowel != es_is_vowel:
                feats_count.deletion_or_addition += 1
                token_count.deletion_or_addition += 1
                continue

            # handle diphthong cases
            if ame_is_vowel and es_is_vowel:
                is_ame_diph = (
                    # (ame_tok in MULTI_CHAR_VOWELS) or 
                    (ame_tok in ENGLISH_MULTI_CHAR_VOWELS)
                    # or (ame_tok in SPANISH_MULTI_CHAR_VOWELS)
                )
                is_es_diph = (
                    # (es_tok in MULTI_CHAR_VOWELS)
                    # or (es_tok in ENGLISH_MULTI_CHAR_VOWELS)
                    # or 
                    (es_tok in SPANISH_MULTI_CHAR_VOWELS)
                )

                # both diphthongs
                if is_ame_diph and is_es_diph:
                    feats_count.double_diphthongs += 1
                    token_count.double_diphthongs += 1
                    continue

                # diphthong -> monothong
                if is_ame_diph != is_es_diph:
                    feats_count.diphthongs_to_monothong += 1
                    token_count.diphthongs_to_monothong += 1
                    continue

            # check for both consonants
            ame_cons_data = PULMONIC_CONSONANTS.get(ame_tok)
            es_cons_data = PULMONIC_CONSONANTS.get(es_tok)
            # unwrap lists if present
            if isinstance(ame_cons_data, list) and ame_cons_data:
                ame_cons_data = ame_cons_data[0]
            if isinstance(es_cons_data, list) and es_cons_data:
                es_cons_data = es_cons_data[0]
            if ame_cons_data is not None and es_cons_data is not None:
                equal_manner = ame_cons_data.get("manner") == es_cons_data.get("manner")
                equal_place = ame_cons_data.get("place") == es_cons_data.get("place")
                equal_voicing = ame_cons_data.get("voice") == es_cons_data.get("voice")

                # manner
                if equal_manner:
                    feats_count.cons_manner_matches += 1
                    token_count.cons_manner_matches += 1
                else:
                    feats_count.cons_manner_diff += 1
                    token_count.cons_manner_diff += 1

                # place
                if equal_place:
                    feats_count.cons_place_matches += 1
                    token_count.cons_place_matches += 1
                else:
                    feats_count.cons_place_diff += 1
                    token_count.cons_place_diff += 1

                # voicing
                if equal_voicing:
                    feats_count.cons_voicing_matches += 1
                    token_count.cons_voicing_matches += 1
                else:
                    feats_count.cons_voicing_diff += 1
                    token_count.cons_voicing_diff += 1
            else:
                feats_count.deletion_or_addition += 1
                token_count.deletion_or_addition += 1

        # run model stub (placeholder for future model integration)
        model_out = PPS_v2.model_stub(feats_count, token_feat_counts)

        return PPS_v2.pps_v2_feats_result(
            total_feats=feats_count,
            split_feats=token_feat_counts,
            norm_ame_ipa=ame_ipa_norm,
            norm_es_ipa=es_ipa_norm,
            alignment=alignment,
            model_output=model_out,
        )

    @staticmethod
    def model_stub(total_feats: "PPS_v2.pps_v2_feats", split_feats: list["PPS_v2.pps_v2_feats"]) -> int:
        """Simple scoring placeholder that returns an integer score derived
        from the extracted feature counts.

        Formula (simple heuristic):
            score = sum(matches) - sum(diffs) - 2 * deletion_or_addition - diphthongs_to_monothong

        This uses available counts so the frontend/backend get a usable
        integer value instead of a zeroed dict.
        """
        matches = (
            total_feats.cons_voicing_matches
            + total_feats.cons_place_matches
            + total_feats.cons_manner_matches
            + total_feats.vow_roundness_matches
            + total_feats.vow_backness_matches
            + total_feats.vow_openness_matches
            + total_feats.vow_tense_matches
        )

        diffs = (
            total_feats.cons_voicing_diff
            + total_feats.cons_place_diff
            + total_feats.cons_manner_diff
            + total_feats.vow_roundness_diff
            + total_feats.vow_backness_diff
            + total_feats.vow_openness_diff
            + total_feats.vow_tense_diff
        )

        penalty = (
            2 * total_feats.deletion_or_addition
            + total_feats.diphthongs_to_monothong
            + total_feats.double_diphthongs
        )

        score = matches - diffs - penalty

        # ensure integer
        return int(score)
