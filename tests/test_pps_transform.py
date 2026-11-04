from cognate_continuum import PPSTransform, sets
from cognate_continuum.transformations.pps_transform import AlignedSegment, FeatureChange


FEATURE_KEYS = (
    "CAD",
    "VAD",
    "CSubSame",
    "CSubDiff",
    "VSubSame",
    "VSubDiff",
    "Cons",
    "COns",
    "CCoda",
    "StrC",
    "SyllC",
    "LOoC",
)

FORMULA_FEATURE_KEYS = (
    "LocC_onset",
    "CAD",
    "CSubDiff",
    "CCoda",
    "VAD",
    "VSubDiff",
    "VSubSame",
)

TRACE_KEYS = (
    "normalized_forms",
    "alignment_trace",
    "consonant_trace",
    "vowel_trace",
)


def feature_subset(result: dict) -> dict:
    return {key: result[key] for key in FEATURE_KEYS}


def test_pps_normalize_pair_strips_outer_wrappers():
    ame, es = PPSTransform._normalize_pair("/ˈabjuːz/", "[a'βus]")

    assert ame == "ˈabjuːz"
    assert es == "a'βus"


def test_pps_tokenize_ipa_keeps_affricates_and_multichar_vowels():
    assert PPSTransform.tokenize_ipa("/ɪˈmæd͡ʒ.ɪn/") == ["ɪ", "m", "æ", "d͡ʒ", "ɪ", "n"]
    assert PPSTransform.tokenize_ipa("/ɑˈkjuː.mju.leɪt/") == ["ɑ", "k", "ju", "m", "ju", "l", "eɪ", "t"]


def test_pps_multichar_vowel_sets_are_ipa_like():
    assert {"ɑɪ", "ɔɪ", "ɪə", "ʊə"}.issubset(sets.ENGLISH_MULTI_CHAR_VOWELS)
    assert {"aj", "ej", "ja", "je", "jo", "ju", "oj", "wa", "we", "wi", "wo"}.issubset(
        sets.SPANISH_MULTI_CHAR_VOWELS
    )
    assert {"ai", "ay", "ei", "ey", "ie", "io", "ua", "ue", "ui", "uo"}.isdisjoint(
        sets.SPANISH_MULTI_CHAR_VOWELS
    )
    assert len(sets.MULTI_CHAR_VOWELS) == len(set(sets.MULTI_CHAR_VOWELS))


def test_pps_tokenize_ipa_uses_ipa_like_diphthongs():
    assert PPSTransform.tokenize_ipa("/ɑɪ.ɔɪ.ɪə.ʊə/") == ["ɑɪ", "ɔɪ", "ɪə", "ʊə"]
    assert PPSTransform.tokenize_ipa("/au.aj.eu.ej.ja.je.jo.ju.oj.wa.we.wi.wo/") == [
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


def test_pps_tokenize_ipa_uses_language_specific_vowels():
    assert PPSTransform.tokenize_ipa("/ɑɪ.ɔɪ.ɪə.ʊə/", "ame") == ["ɑɪ", "ɔɪ", "ɪə", "ʊə"]
    assert PPSTransform.tokenize_ipa("/aj.ej.ja.je.jo.ju.oj.wa.we.wi.wo/", "es") == [
        "aj",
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
    assert PPSTransform.tokenize_ipa("/ai.ei.ie.io.ua.ue.ui.uo/", "es") == [
        "a",
        "i",
        "e",
        "i",
        "i",
        "e",
        "i",
        "o",
        "u",
        "a",
        "u",
        "e",
        "u",
        "i",
        "u",
        "o",
    ]


def test_pps_tag_roles_marks_simple_onset_nucleus_coda():
    assert PPSTransform.tag_roles(["k", "ɹ", "i", "t"]) == ["onset", "onset", "nucleus", "coda"]


def test_pps_tag_roles_splits_intervocalic_clusters():
    ame_tokens = ["d", "e", "m", "ə", "n", "s", "t", "ɹ", "eɪ", "t"]
    es_full_tokens = ["d", "e", "m", "o", "s", "t", "r", "a", "r"]
    es_stem_tokens = ["d", "e", "m", "o", "s", "t", "r"]

    assert PPSTransform.tag_roles(ame_tokens, "ame") == [
        "onset", "nucleus", "onset", "nucleus", "coda",
        "onset", "onset", "onset", "nucleus", "coda",
    ]
    assert PPSTransform.tag_roles(es_full_tokens, "es") == [
        "onset", "nucleus", "onset", "nucleus", "coda",
        "onset", "onset", "nucleus", "coda",
    ]
    assert PPSTransform.tag_roles(es_stem_tokens, "es") == [
        "onset", "nucleus", "onset", "nucleus", "coda", "coda", "coda",
    ]


def test_pps_alignment_carries_roles_and_indices():
    aligned = PPSTransform.align_segments_with_roles(["k", "ɹ", "i"], ["k", "r", "i"])

    assert aligned[1] == AlignedSegment(
        left_token="ɹ",
        right_token="r",
        left_role="onset",
        right_role="onset",
        left_index=1,
        right_index=1,
    )


def test_pps_align_segments_keeps_pair_compatibility():
    assert PPSTransform.align_segments(["k", "ɹ", "i"], ["k", "i"]) == [
        ("k", "k"),
        ("ɹ", None),
        ("i", "i"),
    ]


def test_pps_alignment_prefers_vowel_to_vowel_over_cross_class_substitution():
    aligned = PPSTransform.align_segments_with_roles(
        ["d", "ɪ", "z", "aɪ", "ɹ"],
        ["d", "e", "s", "e"],
    )

    assert [(cell.left_token, cell.right_token) for cell in aligned] == [
        ("d", "d"),
        ("ɪ", "e"),
        ("z", "s"),
        ("aɪ", "e"),
        ("ɹ", None),
    ]
    assert aligned[3].left_role == "nucleus"
    assert aligned[3].right_role == "nucleus"


def test_pps_alignment_keeps_intervocalic_vowels_aligned():
    aligned = PPSTransform.align_segments_with_roles(
        ["d", "e", "m", "ə", "n", "s", "t", "ɹ", "eɪ", "t"],
        ["d", "e", "m", "o", "s", "t", "r"],
    )

    assert [(cell.left_token, cell.right_token) for cell in aligned[:5]] == [
        ("d", "d"),
        ("e", "e"),
        ("m", "m"),
        ("ə", "o"),
        ("n", None),
    ]
    assert aligned[3].left_role == "nucleus"
    assert aligned[3].right_role == "nucleus"


# def test_pps_alphabetize_current_alignment_snapshot():
#     result = PPSTransform.extract_features("/ˈælfəbetaɪz/", "/alfa'βetis/")

#     assert feature_subset(result) == {
#         "CAD": 0,
#         "VAD": 0,
#         "CSubSame": 1,
#         "CSubDiff": 1,
#         "VSubSame": 2,
#         "VSubDiff": 1,
#         "Cons": 1,
#         "COns": 1,
#         "CCoda": 1,
#         "StrC": 1,
#         "SyllC": 0,
#         "LOoC": "coda",
#     }
#     assert [
#         (cell.left_token, cell.right_token, cell.left_role, cell.right_role)
#         for cell in result["alignment"]
#     ] == [
#         ("æ", "a", "nucleus", "nucleus"),
#         ("l", "l", "coda", "coda"),
#         ("f", "f", "onset", "onset"),
#         ("ə", "a", "nucleus", "nucleus"),
#         ("b", "β", "onset", "onset"),
#         ("e", "e", "nucleus", "nucleus"),
#         ("t", "t", "onset", "onset"),
#         ("aɪ", "i", "nucleus", "nucleus"),
#         ("z", "s", "coda", "coda"),
#     ]
#     assert result["consonant_changes"] == [
#         FeatureChange("b", "β", "onset", "onset", "CSubDiff"),
#         FeatureChange("z", "s", "coda", "coda", "CSubSame"),
#     ]
#     assert result["vowel_changes"] == [
#         FeatureChange("æ", "a", "nucleus", "nucleus", "VSubSame"),
#         FeatureChange("ə", "a", "nucleus", "nucleus", "VSubSame"),
#         FeatureChange("aɪ", "i", "nucleus", "nucleus", "VSubDiff"),
#     ]
    


def test_pps_extract_labels_reports_stress_syllable_and_location():
    labels = PPSTransform.extract_labels("/ɑˈkjuː.mju.leɪt/", "/a.ku'mul/")

    assert labels == {
        "StrC": 1,
        "SyllC": 1,
        "LOoC": "coda",
    }


def test_pps_extract_features_detects_no_change():
    result = PPSTransform.extract_features("/a'βus/", "/a'βus/")

    assert feature_subset(result) == {
        "CAD": 0,
        "VAD": 0,
        "CSubSame": 0,
        "CSubDiff": 0,
        "VSubSame": 0,
        "VSubDiff": 0,
        "Cons": 0,
        "COns": 0,
        "CCoda": 0,
        "StrC": 0,
        "SyllC": 0,
        "LOoC": "none",
    }


def test_pps_extract_features_accumulate_acumul_current_alignment():
    result = PPSTransform.extract_features("/ɑˈkjuː.mju.leɪt/", "/a.ku'mul/")

    assert feature_subset(result) == {
        "CAD": 1,
        "VAD": 1,
        "CSubSame": 0,
        "CSubDiff": 0,
        "VSubSame": 3,
        "VSubDiff": 0,
        "Cons": 0,
        "COns": 0,
        "CCoda": 1,
        "StrC": 1,
        "SyllC": 1,
        "LOoC": "coda",
    }


def test_pps_extract_features_counts_onset_consonant_deletion():
    result = PPSTransform.extract_features("/kɹi/", "/ki/")

    assert result["CAD"] == 1
    assert result["Cons"] == 1
    assert result["COns"] == 1
    assert result["CCoda"] == 0


def test_pps_extract_features_counts_similar_coda_consonant_substitution():
    result = PPSTransform.extract_features("/ad/", "/at/")

    assert result["CSubSame"] == 1
    assert result["Cons"] == 0
    assert result["COns"] == 0
    assert result["CCoda"] == 1


def test_pps_extract_features_keeps_affricate_substitution_single_cell():
    result = PPSTransform.extract_features("/ɪˈmæd͡ʒ.ɪn/", "/i'ma.xin/")

    assert result["CAD"] == 0
    assert result["CSubDiff"] == 1
    assert result["COns"] == 1
    assert result["CCoda"] == 0
    assert any(
        cell.left_token == "dʒ" and cell.right_token == "x"
        for cell in result["alignment"]
    )


def test_pps_extract_features_counts_csubsame_and_csubdiff_coda_roles():
    result = PPSTransform.extract_features("/daɪˈvʌld͡ʒ/", "/di'βulɣ/")

    assert result["CSubSame"] == 0
    assert result["CSubDiff"] == 2
    assert result["Cons"] == 1
    assert result["COns"] == 1
    assert result["CCoda"] == 1


def test_pps_extract_features_records_feature_change_buckets():
    consonant_deletion = PPSTransform.extract_features("/kɹi/", "/ki/")
    consonant_same = PPSTransform.extract_features("/aɹ/", "/ar/")
    consonant_diff = PPSTransform.extract_features("/ad/", "/at/")
    vowel_deletion = PPSTransform.extract_features("/at/", "/t/")
    vowel_same = PPSTransform.extract_features("/ɪ/", "/i/")
    vowel_diff = PPSTransform.extract_features("/i/", "/a/")

    assert consonant_deletion["consonant_changes"] == [
        FeatureChange("ɹ", None, "onset", None, "CAD"),
    ]
    assert consonant_same["consonant_changes"] == [
        FeatureChange("ɹ", "r", "coda", "coda", "CSubSame"),
    ]
    assert consonant_diff["consonant_changes"] == [
        FeatureChange("d", "t", "coda", "coda", "CSubSame"),
    ]
    assert vowel_deletion["vowel_changes"] == [
        FeatureChange("a", None, "nucleus", None, "VAD"),
    ]
    assert vowel_same["vowel_changes"] == [
        FeatureChange("ɪ", "i", "nucleus", "nucleus", "VSubSame"),
    ]
    assert vowel_diff["vowel_changes"] == [
        FeatureChange("i", "a", "nucleus", "nucleus", "VSubDiff"),
    ]


def test_pps_extract_feature_bundle_returns_calculator_fields():
    bundle = PPSTransform.extract_feature_bundle("/ɑˈkjuː.mju.leɪt/", "/a.ku'mul/")

    assert all(key in bundle for key in FORMULA_FEATURE_KEYS)
    assert bundle["LocC"] == "coda"
    assert bundle["LOoC"] == "coda"
    assert bundle["LocC_onset"] == 0
    assert bundle["CAD"] == 1
    assert bundle["VAD"] == 1
    assert bundle["VSubSame"] == 3
    assert bundle["VSubDiff"] == 0


def test_pps_extract_feature_details_returns_compact_trace_fields():
    bundle = PPSTransform.extract_feature_bundle("/ɪˈmæd͡ʒ.ɪn/", "/i'ma.xin/")
    traces = PPSTransform.extract_feature_details("/ɪˈmæd͡ʒ.ɪn/", "/i'ma.xin/", bundle)

    assert all(key in traces for key in TRACE_KEYS)
    assert "AME normalized=ɪˈmædʒ.ɪn" in traces["normalized_forms"]
    assert "dʒ/onset" in traces["normalized_forms"]
    assert "dʒ->x" in traces["alignment_trace"]
    assert "dʒ->x (onset->onset; CSubDiff)" in traces["consonant_trace"]
    assert "ɪ->i (nucleus->nucleus; VSubSame)" in traces["vowel_trace"]
    assert "location_trace" not in traces

def test_removal_of_tie_bars():
    assert "d͡ʒ".replace(sets.UPPER_TIE_BAR, "") == "dʒ"
    assert "t͡ʃ".replace(sets.UPPER_TIE_BAR, "") == "tʃ"
