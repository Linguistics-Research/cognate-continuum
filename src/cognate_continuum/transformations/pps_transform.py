"""
backend.modules.transformations.pps_transform

PPS-specific normalization and feature extraction helpers.

The PPS calculator itself stays in calculations/pps_calc.py. This module is
responsible for turning raw IPA pair inputs into a deterministic feature bundle
that can be scored by the PPS formula.
"""

import unicodedata
from typing import Any

from .handle_ipa import HandleIPA

"""
Consonant pairs for CSubSame:
p - b 
b - β
β - v
f - v
ɹ - r
ϑ - t
ð - d
s - z
ʃ - ʒ
ɣ - g
k -g

Two-grapheme single vowels
eɪ, aɪ, oʊ, ju, jə, wɪ, juː, ʌɪ, je, jo, ja

Vowel pairs for VSubSame
i- ɪ
e - ɛ
o - ɔ
æ - a - ɑ
ə - ʌ
ʊ - u
"""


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
		frozenset(("k", "g")),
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
	def canonicalize_ipa(ipa_text: str | None) -> str:
		"""Apply only minimal cleanup so stress and other contrasts remain visible."""
		return HandleIPA.pps_ipa_strip(ipa_text)

	@staticmethod
	def normalize_pair(ame_ipa: str | None, es_ipa: str | None) -> tuple[str, str]:
		"""Canonicalize a cognate pair without losing stress markers."""
		return (
			PPSTransform.canonicalize_ipa(ame_ipa),
			PPSTransform.canonicalize_ipa(es_ipa),
		)

	@staticmethod
	def extract_stress_change(ame_ipa: str | None, es_ipa: str | None) -> int:
		"""
		Detect whether the primary stress position differs between the two forms. (StrC)

		This is the first implemented PPS feature family and is intentionally
		deterministic: it compares the count of vowel nuclei before the first
		primary stress marker in each canonicalized string.
		"""
		ame_clean, es_clean = PPSTransform.normalize_pair(ame_ipa, es_ipa)
		return 1 if PPSTransform._stress_nucleus_index(ame_clean) != PPSTransform._stress_nucleus_index(es_clean) else 0

	@staticmethod
	def extract_syllable_change(ame_ipa: str | None, es_ipa: str | None) -> int:
		"""
		Detect whether the number of syllables differs between the two forms (SyllC)

		This uses a single deterministic syllable heuristic over the canonicalized
		forms: count vowel nuclei, treats specified marks as syllable breaks.
		"""
		ame_clean, es_clean = PPSTransform.normalize_pair(ame_ipa, es_ipa)
		return 1 if PPSTransform._syllable_count(ame_clean) != PPSTransform._syllable_count(es_clean) else 0

	@staticmethod
	def extract_cad(ame_ipa: str | None, es_ipa: str | None) -> int:
		"""
		Count consonant additions or deletions (CAD).

		Uses symmetric set difference of consonant inventories: unique consonants
		that appear in one form but not the other.

		Example: accumulate /ɑˈkjuː.mju.leɪt/ vs acumul /a.ku'mul/
		has CAD=2 (unique consonants {j, t} in English but not Spanish).

		NOTE: Counts unique consonant types, not individual occurrences or positions.
		"""
		ame_clean, es_clean = PPSTransform.normalize_pair(ame_ipa, es_ipa)
		ame_consonants = set(PPSTransform._extract_consonants(ame_clean))
		es_consonants = set(PPSTransform._extract_consonants(es_clean))

		# Symmetric difference: consonants in either set but not both
		difference = ame_consonants.symmetric_difference(es_consonants)
		return len(difference)

	@staticmethod
	def extract_csubsame(ame_ipa: str | None, es_ipa: str | None) -> int:
		"""
		Count consonant substitutions with one featural change (CSubSame).

		Substitutions are extracted from replacement spans in a deterministic
		sequence alignment. Insertions/deletions are handled by CAD and are not
		counted here.
		"""
		ame_clean, es_clean = PPSTransform.normalize_pair(ame_ipa, es_ipa)
		ame_consonants = PPSTransform._extract_consonants(ame_clean)
		es_consonants = PPSTransform._extract_consonants(es_clean)

		pairs = PPSTransform._consonant_substitution_pairs(ame_consonants, es_consonants)
		return sum(1 for left, right in pairs if left != right and frozenset((left, right)) in PPSTransform.CSUBSAME_PAIRS)

	@staticmethod
	def extract_csubdiff(ame_ipa: str | None, es_ipa: str | None) -> int:
		"""
		Count consonant substitutions with multiple featural changes (CSubDiff).

		Substitutions are extracted from replacement spans in a deterministic
		sequence alignment. Any replacement pair that is not in the CSubSame map
		is counted as CSubDiff.
		"""
		ame_clean, es_clean = PPSTransform.normalize_pair(ame_ipa, es_ipa)
		ame_consonants = PPSTransform._extract_consonants(ame_clean)
		es_consonants = PPSTransform._extract_consonants(es_clean)

		pairs = PPSTransform._consonant_substitution_pairs(ame_consonants, es_consonants)
		return sum(1 for left, right in pairs if left != right and frozenset((left, right)) not in PPSTransform.CSUBSAME_PAIRS)

	@staticmethod
	def extract_ccoda(ame_ipa: str | None, es_ipa: str | None) -> int:
		"""
		Count consonant substitutions that occur in coda position (CCoda).

		A substitution contributes to CCoda when the English-side consonant in
		the aligned substitution event is classified as coda in its syllable.
		"""
		ame_clean, es_clean = PPSTransform.normalize_pair(ame_ipa, es_ipa)
		ame_consonants = PPSTransform._extract_consonants(ame_clean)
		es_consonants = PPSTransform._extract_consonants(es_clean)
		ame_roles = PPSTransform._consonant_roles(ame_clean)

		events = PPSTransform._consonant_substitution_events(ame_consonants, es_consonants)
		count = 0
		for event in events:
			left_index = event["left_index"]
			if left_index < len(ame_roles) and ame_roles[left_index] == "coda":
				count += 1
		return count

	@staticmethod
	def extract_cons(ame_ipa: str | None, es_ipa: str | None) -> int:
		"""
		Count consonant substitutions that occur in onset position (COns).

		A substitution contributes to COns when the English-side consonant in the
		aligned substitution event is classified as onset in its syllable.
		"""
		ame_clean, es_clean = PPSTransform.normalize_pair(ame_ipa, es_ipa)
		ame_consonants = PPSTransform._extract_consonants(ame_clean)
		es_consonants = PPSTransform._extract_consonants(es_clean)
		ame_roles = PPSTransform._consonant_roles(ame_clean)

		events = PPSTransform._consonant_substitution_events(ame_consonants, es_consonants)
		count = 0
		for event in events:
			left_index = event["left_index"]
			if left_index < len(ame_roles) and ame_roles[left_index] == "onset":
				count += 1
		return count

	@staticmethod
	def extract_vad(ame_ipa: str | None, es_ipa: str | None) -> int:
		"""
		Count vowel additions or deletions (VAD).

		This aligns extracted vowel units with Levenshtein backtrace and counts
		only insert/delete operations. Substitutions are handled by VSub features.
		"""
		ame_clean, es_clean = PPSTransform.normalize_pair(ame_ipa, es_ipa)
		ame_vowels = PPSTransform._extract_vowel_units(ame_clean)
		es_vowels = PPSTransform._extract_vowel_units(es_clean)

		m = len(ame_vowels)
		n = len(es_vowels)

		dp = [[0] * (n + 1) for _ in range(m + 1)]
		for i in range(m + 1):
			dp[i][0] = i
		for j in range(n + 1):
			dp[0][j] = j

		for i in range(1, m + 1):
			for j in range(1, n + 1):
				sub_cost = 0 if ame_vowels[i - 1] == es_vowels[j - 1] else 1
				dp[i][j] = min(
					dp[i - 1][j] + 1,
					dp[i][j - 1] + 1,
					dp[i - 1][j - 1] + sub_cost,
				)

		vad = 0
		i, j = m, n
		while i > 0 or j > 0:
			has_diag = i > 0 and j > 0
			has_del = i > 0
			has_ins = j > 0

			sub_cost = None
			can_diag = False
			if has_diag:
				sub_cost = 0 if ame_vowels[i - 1] == es_vowels[j - 1] else 1
				can_diag = dp[i][j] == dp[i - 1][j - 1] + sub_cost

			can_del = has_del and dp[i][j] == dp[i - 1][j] + 1
			can_ins = has_ins and dp[i][j] == dp[i][j - 1] + 1

			# Prefer diagonal on ties so substitutions don't inflate VAD.
			if can_diag:
				i -= 1
				j -= 1
				continue

			if can_del:
				vad += 1
				i -= 1
				continue

			if can_ins:
				vad += 1
				j -= 1
				continue

			# Fallback guard.
			if i > 0:
				vad += 1
				i -= 1
			elif j > 0:
				vad += 1
				j -= 1

		return vad

	@staticmethod
	def extract_vsubsame(ame_ipa: str | None, es_ipa: str | None) -> int:
		"""
		Count vowel substitutions with one featural change (VSubSame).

		Substitutions are extracted from deterministic alignment of vowel units.
		Insertions/deletions are handled by VAD and are not counted here.
		"""
		ame_clean, es_clean = PPSTransform.normalize_pair(ame_ipa, es_ipa)
		ame_vowels = PPSTransform._extract_vowel_units(ame_clean)
		es_vowels = PPSTransform._extract_vowel_units(es_clean)

		pairs = PPSTransform._vowel_substitution_pairs(ame_vowels, es_vowels)
		return sum(1 for left, right in pairs if left != right and frozenset((left, right)) in PPSTransform.VSUBSAME_PAIRS)

	@staticmethod
	def extract_vsubdiff(ame_ipa: str | None, es_ipa: str | None) -> int:
		"""
		Count vowel substitutions with multiple featural changes (VSubDiff / v_sub_diff)

		Substitutions are extracted from deterministic alignment of vowel units.
		Insertions/deletions are handled by VAD and are not counted here.
		"""
		ame_clean, es_clean = PPSTransform.normalize_pair(ame_ipa, es_ipa)
		ame_vowels = PPSTransform._extract_vowel_units(ame_clean)
		es_vowels = PPSTransform._extract_vowel_units(es_clean)

		pairs = PPSTransform._vowel_substitution_pairs(ame_vowels, es_vowels)
		return sum(1 for left, right in pairs if left != right and frozenset((left, right)) not in PPSTransform.VSUBSAME_PAIRS)

	# @staticmethod
	# def extract_vstress(ame_ipa: str | None, es_ipa: str | None) -> int:
	# 	"""
	# 	Count vowel substitutions that occur in a stressed syllable (VStress).

	# 	A substitution contributes when its vowel index aligns with the primary
	# 	stress nucleus index in either the English or Spanish form.
	# 	"""
	# 	ame_clean, es_clean = PPSTransform.normalize_pair(ame_ipa, es_ipa)
	# 	ame_vowels = PPSTransform._extract_vowel_units(ame_clean)
	# 	es_vowels = PPSTransform._extract_vowel_units(es_clean)

	# 	events = PPSTransform._vowel_substitution_events(ame_vowels, es_vowels)
	# 	ame_stress_index = PPSTransform._stress_nucleus_index(ame_clean)
	# 	es_stress_index = PPSTransform._stress_nucleus_index(es_clean)

	# 	if ame_stress_index is None and es_stress_index is None:
	# 		return 0

	# 	count = 0
	# 	for event in events:
	# 		is_stressed_on_ame = ame_stress_index is not None and event["left_index"] == ame_stress_index
	# 		is_stressed_on_es = es_stress_index is not None and event["right_index"] == es_stress_index
	# 		if not (is_stressed_on_ame or is_stressed_on_es):
	# 			continue

	# 		# Treat glide+vowel units (e.g., ju) and plain vowels (u) as the same
	# 		# stressed nucleus so glide-only differences don't count as VStress.
	# 		left_nucleus = PPSTransform._vowel_nucleus(event["left"])
	# 		right_nucleus = PPSTransform._vowel_nucleus(event["right"])
	# 		if left_nucleus != right_nucleus:
	# 			count += 1

	# 	return count

	@staticmethod
	def extract_location_of_change(ame_ipa: str | None, es_ipa: str | None) -> str:
		"""
		Classify where the main form difference sits: none, onset, medial, or coda. (LocC)

		This is a deterministic heuristic based on shared prefix/suffix structure.
		It is designed to match the paper's worked examples before more advanced
		alignment logic is introduced.
		"""
		ame_clean, es_clean = PPSTransform.normalize_pair(ame_ipa, es_ipa)
		ame_comp = PPSTransform._comparison_form(ame_clean)
		es_comp = PPSTransform._comparison_form(es_clean)

		if ame_comp == es_comp:
			return "none"

		# Always use character-level comparison for reliability
		ame_chars = PPSTransform._comparison_chars(ame_comp)
		es_chars = PPSTransform._comparison_chars(es_comp)
		prefix = PPSTransform._common_prefix_len(ame_chars, es_chars)
		suffix = PPSTransform._common_suffix_len(ame_chars, es_chars)
		
		# Priority: check suffix first (no suffix = coda change)
		# Then prefix (no prefix = onset change)
		# Both present = medial change
		if suffix == 0:
			return "coda"
		elif prefix == 0:
			return "onset"
		else:
			return "medial"

	@staticmethod
	def _stress_nucleus_index(ipa_text: str) -> int | None:
		stress_markers = ("ˈ", "'")
		vowels = set("aeiouyɑæɛɪɔʊɜəøœɐĩũẽõɨʏʌɒɟ")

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
			if character in vowels:
				if not previous_was_vowel:
					count += 1
				previous_was_vowel = True
			else:
				previous_was_vowel = False

		return count

	@staticmethod
	def _comparison_form(ipa_text: str) -> str:
		cleaned = ipa_text.replace("ˈ", "").replace("'", "").replace("ˌ", "")
		cleaned = cleaned.replace("r", "ɹ")
		return cleaned

	@staticmethod
	def _comparison_chars(ipa_text: str) -> list[str]:
		return [character for character in ipa_text if character not in {".", " ", ","}]

	@staticmethod
	def _common_prefix_len(left: list[str], right: list[str]) -> int:
		limit = min(len(left), len(right))
		for index in range(limit):
			if left[index] != right[index]:
				return index
		return limit

	@staticmethod
	def _common_suffix_len(left: list[str], right: list[str]) -> int:
		left_index = len(left) - 1
		right_index = len(right) - 1
		count = 0
		while left_index >= 0 and right_index >= 0 and left[left_index] == right[right_index]:
			count += 1
			left_index -= 1
			right_index -= 1
		return count

	@staticmethod
	def _extract_consonants(ipa_text: str) -> list[str]:
		"""Extract consonants from canonicalized IPA text."""
		vowels = set("aeiouyɑæɛɪɔʊɜəøœɐĩũẽõɨʏʌɒɟ")
		# IPA markers and diacritics to skip (stress, length, nasalization, etc)
		skip = {"ˈ", "'", "ˌ", ".", " ", ",", "/", "[", "]", "(", ")", "ː", "ˑ", "̃"}
		consonants = []
		for char in ipa_text:
			if unicodedata.category(char) in {"Cf", "Mn"}:
				continue
			if char not in skip and char not in vowels:
				consonants.append(char)
		return consonants

	@staticmethod
	def _extract_vowel_units(ipa_text: str) -> list[str]:
		"""Extract vowel units (single or modeled multi-char vowels) from IPA text."""
		vowels = set("aeiouyɑæɛɪɔʊɜəøœɐĩũẽõɨʏʌɒɟ")
		multi_char_vowels = ["eɪ", "aɪ", "oʊ", "ju", "jə", "wɪ", "ʌɪ", "je", "jo", "ja"]
		boundary = {"ˈ", "'", "ˌ", ".", " ", ",", "/", "[", "]", "(", ")"}
		skip_non_boundary = {"ː", "ˑ", "̃"}

		units: list[str] = []
		index = 0
		while index < len(ipa_text):
			ch = ipa_text[index]

			if ch in boundary:
				index += 1
				continue

			if ch in skip_non_boundary or unicodedata.category(ch) in {"Cf", "Mn"}:
				index += 1
				continue

			matched = None
			for token in multi_char_vowels:
				if ipa_text.startswith(token, index):
					matched = token
					break

			if matched is not None:
				units.append(matched)
				index += len(matched)
				continue

			if ch in vowels:
				units.append(ch)

			index += 1

		return units

	# @staticmethod
	# def _vowel_nucleus(vowel_unit: str) -> str:
	# 	"""Return the nucleus portion of a vowel unit for stressed-vowel comparison."""
	# 	if vowel_unit.startswith(("j", "w")) and len(vowel_unit) > 1:
	# 		return vowel_unit[1:]
	# 	return vowel_unit

	@staticmethod
	def _vowel_substitution_pairs(ame_vowels: list[str], es_vowels: list[str]) -> list[tuple[str, str]]:
		"""Return vowel substitution pairs from deterministic Levenshtein alignment."""
		events = PPSTransform._vowel_substitution_events(ame_vowels, es_vowels)
		return [(event["left"], event["right"]) for event in events]

	@staticmethod
	def _vowel_substitution_events(ame_vowels: list[str], es_vowels: list[str]) -> list[dict[str, Any]]:
		"""Return aligned vowel substitution events with sequence indices."""
		m = len(ame_vowels)
		n = len(es_vowels)

		dp = [[0] * (n + 1) for _ in range(m + 1)]
		for i in range(m + 1):
			dp[i][0] = i
		for j in range(n + 1):
			dp[0][j] = j

		for i in range(1, m + 1):
			for j in range(1, n + 1):
				sub_cost = 0 if ame_vowels[i - 1] == es_vowels[j - 1] else 1
				dp[i][j] = min(
					dp[i - 1][j] + 1,
					dp[i][j - 1] + 1,
					dp[i - 1][j - 1] + sub_cost,
				)

		events_reversed: list[dict[str, Any]] = []
		i, j = m, n
		while i > 0 or j > 0:
			has_diag = i > 0 and j > 0
			has_del = i > 0
			has_ins = j > 0

			sub_cost = None
			can_diag = False
			if has_diag:
				sub_cost = 0 if ame_vowels[i - 1] == es_vowels[j - 1] else 1
				can_diag = dp[i][j] == dp[i - 1][j - 1] + sub_cost

			can_del = has_del and dp[i][j] == dp[i - 1][j] + 1
			can_ins = has_ins and dp[i][j] == dp[i][j - 1] + 1

			if can_diag and sub_cost == 0:
				i -= 1
				j -= 1
				continue

			if can_del and (not can_diag or i > j):
				i -= 1
				continue

			if can_ins and (not can_diag or j > i):
				j -= 1
				continue

			if can_diag:
				if sub_cost == 1:
					events_reversed.append(
						{
							"left": ame_vowels[i - 1],
							"right": es_vowels[j - 1],
							"left_index": i - 1,
							"right_index": j - 1,
						}
					)
				i -= 1
				j -= 1
				continue

			if can_del:
				i -= 1
				continue

			if can_ins:
				j -= 1
				continue

			if i > 0 and j > 0:
				i -= 1
				j -= 1
			elif i > 0:
				i -= 1
			else:
				j -= 1

		events_reversed.reverse()
		return events_reversed

	@staticmethod
	def _consonant_substitution_pairs(ame_consonants: list[str], es_consonants: list[str]) -> list[tuple[str, str]]:
		"""
		Return consonant substitution pairs from Levenshtein alignment.

		This computes a minimal edit alignment with unit costs and then
		backtracks deterministically (preferring diagonal moves on ties) so that
		substitutions are extracted as aligned (left, right) pairs.
		Insertions/deletions are intentionally ignored here because CAD models
		those changes.
		"""
		m = len(ame_consonants)
		n = len(es_consonants)

		# Standard Levenshtein DP table (unit costs)
		dp = [[0] * (n + 1) for _ in range(m + 1)]
		for i in range(m + 1):
			dp[i][0] = i
		for j in range(n + 1):
			dp[0][j] = j

		for i in range(1, m + 1):
			for j in range(1, n + 1):
				sub_cost = 0 if ame_consonants[i - 1] == es_consonants[j - 1] else 1
				dp[i][j] = min(
					dp[i - 1][j] + 1,      # delete
					dp[i][j - 1] + 1,      # insert
					dp[i - 1][j - 1] + sub_cost,  # match/substitute
				)

		events = PPSTransform._consonant_substitution_events(ame_consonants, es_consonants)
		return [(event["left"], event["right"]) for event in events]

	@staticmethod
	def _consonant_substitution_events(ame_consonants: list[str], es_consonants: list[str]) -> list[dict[str, Any]]:
		"""Return aligned substitution events with sequence indices."""
		m = len(ame_consonants)
		n = len(es_consonants)

		dp = [[0] * (n + 1) for _ in range(m + 1)]
		for i in range(m + 1):
			dp[i][0] = i
		for j in range(n + 1):
			dp[0][j] = j

		for i in range(1, m + 1):
			for j in range(1, n + 1):
				sub_cost = 0 if ame_consonants[i - 1] == es_consonants[j - 1] else 1
				dp[i][j] = min(
					dp[i - 1][j] + 1,
					dp[i][j - 1] + 1,
					dp[i - 1][j - 1] + sub_cost,
				)

		events_reversed: list[dict[str, Any]] = []
		i, j = m, n
		while i > 0 or j > 0:
			has_diag = i > 0 and j > 0
			has_del = i > 0
			has_ins = j > 0

			sub_cost = None
			can_diag = False
			if has_diag:
				sub_cost = 0 if ame_consonants[i - 1] == es_consonants[j - 1] else 1
				can_diag = dp[i][j] == dp[i - 1][j - 1] + sub_cost

			can_del = has_del and dp[i][j] == dp[i - 1][j] + 1
			can_ins = has_ins and dp[i][j] == dp[i][j - 1] + 1

			# Exact matches should always take the diagonal.
			if can_diag and sub_cost == 0:
				i -= 1
				j -= 1
				continue

			# On tied costs, prefer indels when remaining lengths differ.
			# This avoids over-counting substitutions in cases like d z ɹ vs d s.
			if can_del and (not can_diag or i > j):
				i -= 1
				continue

			if can_ins and (not can_diag or j > i):
				j -= 1
				continue

			if can_diag:
				if sub_cost == 1:
					events_reversed.append(
						{
							"left": ame_consonants[i - 1],
							"right": es_consonants[j - 1],
							"left_index": i - 1,
							"right_index": j - 1,
						}
					)
				i -= 1
				j -= 1
				continue

			if can_del:
				i -= 1
				continue

			if can_ins:
				j -= 1
				continue

			# Fallback guard for unexpected tie/rounding states.
			if i > 0 and j > 0:
				i -= 1
				j -= 1
			elif i > 0:
				i -= 1
			else:
				j -= 1

		events_reversed.reverse()
		return events_reversed

	@staticmethod
	def _consonant_roles(ipa_text: str) -> list[str]:
		"""
		Classify each extracted consonant as onset or coda within boundary-delimited chunks.

		This is a deterministic heuristic over IPA character boundaries and is
		used only to locate coda substitutions for CCoda.
		"""
		vowels = set("aeiouyɑæɛɪɔʊɜəøœɐĩũẽõɨʏʌɒɟ")
		boundary = {"ˈ", "'", "ˌ", ".", " ", ",", "/", "[", "]", "(", ")"}
		skip_non_boundary = {"ː", "ˑ", "̃"}

		roles: list[str] = []
		chunk: list[str] = []

		def flush_chunk(segment: list[str]) -> None:
			if not segment:
				return
			vowel_positions = [idx for idx, ch in enumerate(segment) if ch in vowels]
			for idx, ch in enumerate(segment):
				if ch in vowels:
					continue
				has_vowel_before = any(v < idx for v in vowel_positions)
				has_vowel_after = any(v > idx for v in vowel_positions)
				if has_vowel_before and not has_vowel_after:
					roles.append("coda")
				else:
					roles.append("onset")

		for ch in ipa_text:
			if ch in boundary:
				flush_chunk(chunk)
				chunk = []
				continue
			if ch in skip_non_boundary or unicodedata.category(ch) in {"Cf", "Mn"}:
				continue
			chunk.append(ch)

		flush_chunk(chunk)
		return roles

	@staticmethod
	def _syllable_count(ipa_text: str) -> int | None:
		vowels = set("aeiouyɑæɛɪɔʊɜəøœɐĩũẽõɨʏʌɒɟ")
		multi_char_vowels = ["eɪ", "aɪ", "oʊ", "ju", "jə", "wɪ", "ʌɪ", "je", "jo", "ja"]
		# Previous PPS prototype skipped stress marks, which made stressed hiatus
		# collapse in several reference examples. The current single rule treats
		# stress marks as boundaries, keeps explicit separators, and ignores only
		# formatting marks. It was determined that "ː" (lengthening), should be considered
		# a boundary (aka syllable break). multi_char_vowels (dipthongs) of course are considered
		boundary = {"ˈ", "'", "ˌ", ".", " ", ",", "/", "[", "]", "(", ")", "ː", ":"}
		skip_non_boundary = {"ˑ", "̃"}

		if not ipa_text:
			return None

		count = 0
		previous_was_vowel = False
		index = 0
		while index < len(ipa_text):
			character = ipa_text[index]

			if character in boundary:
				previous_was_vowel = False
				index += 1
				continue

			# Ignore formatting/combining marks (e.g., zero-width joiner in e‍ɪ)
			# without breaking a current vowel run.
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
	def extract_feature_bundle(ame_ipa: str, es_ipa: str) -> dict[str, Any]:
		"""
		Partial PPS feature bundle.

		Currently implements all PPS feature outputs used by this transform slice.
		"""
		return {
			"StrC": PPSTransform.extract_stress_change(ame_ipa, es_ipa),
			"SyllC": PPSTransform.extract_syllable_change(ame_ipa, es_ipa),
			"LocC": PPSTransform.extract_location_of_change(ame_ipa, es_ipa),
			"LocC_onset": 1 if PPSTransform.extract_location_of_change(ame_ipa, es_ipa) == "onset" else 0,
			"CAD": PPSTransform.extract_cad(ame_ipa, es_ipa),
			"CSubSame": PPSTransform.extract_csubsame(ame_ipa, es_ipa),
			"CSubDiff": PPSTransform.extract_csubdiff(ame_ipa, es_ipa),
			"COns": PPSTransform.extract_cons(ame_ipa, es_ipa),
			"CCoda": PPSTransform.extract_ccoda(ame_ipa, es_ipa),
			"VAD": PPSTransform.extract_vad(ame_ipa, es_ipa),
			"VSubSame": PPSTransform.extract_vsubsame(ame_ipa, es_ipa),
			"VSubDiff": PPSTransform.extract_vsubdiff(ame_ipa, es_ipa),
			# "VStress": PPSTransform.extract_vstress(ame_ipa, es_ipa),
		}

	@staticmethod
	def extract_feature_details(
		ame_ipa: str,
		es_ipa: str,
		features: dict[str, Any] | None = None,
	) -> dict[str, str]:
		"""Return grouped text traces that show how PPS feature values were derived."""
		ame_clean, es_clean = PPSTransform.normalize_pair(ame_ipa, es_ipa)
		bundle = features if features is not None else PPSTransform.extract_feature_bundle(ame_ipa, es_ipa)

		def sequence(values: list[str]) -> str:
			return "[" + ", ".join(values) + "]"

		def event_pairs(events: list[dict[str, Any]]) -> str:
			if not events:
				return "none"
			return ", ".join(
				f"{event['left']}->{event['right']} ({event['left_index']}->{event['right_index']})"
				for event in events
			)

		def role_events(events: list[dict[str, Any]], roles: list[str], role: str) -> list[dict[str, Any]]:
			return [
				event for event in events
				if event["left_index"] < len(roles) and roles[event["left_index"]] == role
			]

		ame_consonants = PPSTransform._extract_consonants(ame_clean)
		es_consonants = PPSTransform._extract_consonants(es_clean)
		ame_consonant_set = set(ame_consonants)
		es_consonant_set = set(es_consonants)
		unique_to_ame = sorted(ame_consonant_set - es_consonant_set)
		unique_to_es = sorted(es_consonant_set - ame_consonant_set)
		consonant_events = PPSTransform._consonant_substitution_events(ame_consonants, es_consonants)
		csubsame_events = [
			event for event in consonant_events
			if frozenset((event["left"], event["right"])) in PPSTransform.CSUBSAME_PAIRS
		]
		csubdiff_events = [
			event for event in consonant_events
			if frozenset((event["left"], event["right"])) not in PPSTransform.CSUBSAME_PAIRS
		]
		ame_roles = PPSTransform._consonant_roles(ame_clean)
		onset_events = role_events(consonant_events, ame_roles, "onset")
		coda_events = role_events(consonant_events, ame_roles, "coda")

		ame_vowels = PPSTransform._extract_vowel_units(ame_clean)
		es_vowels = PPSTransform._extract_vowel_units(es_clean)
		vowel_events = PPSTransform._vowel_substitution_events(ame_vowels, es_vowels)
		vsubsame_events = [
			event for event in vowel_events
			if frozenset((event["left"], event["right"])) in PPSTransform.VSUBSAME_PAIRS
		]
		vsubdiff_events = [
			event for event in vowel_events
			if frozenset((event["left"], event["right"])) not in PPSTransform.VSUBSAME_PAIRS
		]
		vowel_indels = PPSTransform._vowel_indel_events(ame_vowels, es_vowels)
		vowel_indel_text = "none" if not vowel_indels else ", ".join(
			f"{event['op']} {event['value']} ({event['index']})" for event in vowel_indels
		)

		ame_stress_index = PPSTransform._stress_nucleus_index(ame_clean)
		es_stress_index = PPSTransform._stress_nucleus_index(es_clean)
		ame_syllables = PPSTransform._syllable_count(ame_clean)
		es_syllables = PPSTransform._syllable_count(es_clean)
		ame_comp = PPSTransform._comparison_form(ame_clean)
		es_comp = PPSTransform._comparison_form(es_clean)
		ame_chars = PPSTransform._comparison_chars(ame_comp)
		es_chars = PPSTransform._comparison_chars(es_comp)
		prefix = PPSTransform._common_prefix_len(ame_chars, es_chars)
		suffix = PPSTransform._common_suffix_len(ame_chars, es_chars)

		return {
			"normalized_forms": (
				f"AME normalized={ame_clean}; ES normalized={es_clean}."
			),
			"consonant_trace": (
				f"AME consonants={sequence(ame_consonants)}; ES consonants={sequence(es_consonants)}; "
				f"AME consonant set={sequence(sorted(ame_consonant_set))}; "
				f"ES consonant set={sequence(sorted(es_consonant_set))}; "
				f"unique to AME={sequence(unique_to_ame)}; unique to ES={sequence(unique_to_es)}; "
				f"substitution events={event_pairs(consonant_events)}; "
				f"CSubSame events={event_pairs(csubsame_events)}; "
				f"CSubDiff events={event_pairs(csubdiff_events)}; "
				f"AME consonant roles={sequence(ame_roles)}; "
				f"COns events={event_pairs(onset_events)}; CCoda events={event_pairs(coda_events)}; "
				f"CAD={bundle.get('CAD')}; CSubSame={bundle.get('CSubSame')}; "
				f"CSubDiff={bundle.get('CSubDiff')}; COns={bundle.get('COns')}; CCoda={bundle.get('CCoda')}."
			),
			"vowel_trace": (
				f"AME vowel units={sequence(ame_vowels)}; ES vowel units={sequence(es_vowels)}; "
				f"vowel insert/delete operations={vowel_indel_text}; "
				f"substitution events={event_pairs(vowel_events)}; "
				f"VSubSame events={event_pairs(vsubsame_events)}; "
				f"VSubDiff events={event_pairs(vsubdiff_events)}; "
				f"VAD={bundle.get('VAD')}; VSubSame={bundle.get('VSubSame')}; "
				f"VSubDiff={bundle.get('VSubDiff')}."
			),
			"location_trace": (
				f"Comparison chars AME={sequence(ame_chars)}; ES={sequence(es_chars)}; "
				f"shared prefix length={prefix}; shared suffix length={suffix}; "
				f"LocC={bundle.get('LocC')}; LocC_onset={bundle.get('LocC_onset')}."
			),
			"stress_syllable_trace": (
				f"Stress nucleus index AME={ame_stress_index}, ES={es_stress_index}; "
				f"syllable count AME={ame_syllables}, ES={es_syllables}; "
				f"StrC={bundle.get('StrC')}; SyllC={bundle.get('SyllC')}."
			),
		}

	@staticmethod
	def _vowel_indel_events(ame_vowels: list[str], es_vowels: list[str]) -> list[dict[str, Any]]:
		"""Return vowel insertion/deletion operations using the same VAD backtrace."""
		m = len(ame_vowels)
		n = len(es_vowels)

		dp = [[0] * (n + 1) for _ in range(m + 1)]
		for i in range(m + 1):
			dp[i][0] = i
		for j in range(n + 1):
			dp[0][j] = j

		for i in range(1, m + 1):
			for j in range(1, n + 1):
				sub_cost = 0 if ame_vowels[i - 1] == es_vowels[j - 1] else 1
				dp[i][j] = min(
					dp[i - 1][j] + 1,
					dp[i][j - 1] + 1,
					dp[i - 1][j - 1] + sub_cost,
				)

		events_reversed: list[dict[str, Any]] = []
		i, j = m, n
		while i > 0 or j > 0:
			has_diag = i > 0 and j > 0
			has_del = i > 0
			has_ins = j > 0

			sub_cost = None
			can_diag = False
			if has_diag:
				sub_cost = 0 if ame_vowels[i - 1] == es_vowels[j - 1] else 1
				can_diag = dp[i][j] == dp[i - 1][j - 1] + sub_cost

			can_del = has_del and dp[i][j] == dp[i - 1][j] + 1
			can_ins = has_ins and dp[i][j] == dp[i][j - 1] + 1

			if can_diag:
				i -= 1
				j -= 1
				continue

			if can_del:
				events_reversed.append({"op": "delete", "value": ame_vowels[i - 1], "index": i - 1})
				i -= 1
				continue

			if can_ins:
				events_reversed.append({"op": "insert", "value": es_vowels[j - 1], "index": j - 1})
				j -= 1
				continue

			if i > 0:
				events_reversed.append({"op": "delete", "value": ame_vowels[i - 1], "index": i - 1})
				i -= 1
			elif j > 0:
				events_reversed.append({"op": "insert", "value": es_vowels[j - 1], "index": j - 1})
				j -= 1

		events_reversed.reverse()
		return events_reversed
