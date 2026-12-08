import pytest
from cognate_continuum import PHORCalc, PHORTransform, DiscStar
from cognate_continuum import WeberOrden as WO

"""
test all primary functionality
"""
def test_orthographic_levenshtein_distance():
    assert PHORCalc.orthographic_levenshtein_distance("one", "one").get("ld") == 0
    assert PHORCalc.orthographic_levenshtein_distance("oner", "one").get("ld") == 1
    assert PHORCalc.orthographic_levenshtein_distance("o", "e").get("ld") == 1
    assert PHORCalc.orthographic_levenshtein_distance("oe", "eo").get("ld") == 2

def test_phonological_levenshtein_distance_identity_does_not_crash():
    out = PHORCalc.phonological_levenshtein_distance("one", "one")
    assert out["ld"] == 0
    assert out["nld"] == 1.0

def test_two_char_disc_star_convert_collapses_digraphs():
    assert PHORCalc.two_char_disc_star_convert("tʃeɪ") == "J1"
    assert PHORCalc.two_char_disc_star_tokenize("tʃeɪ") == ["tʃ", "eɪ"]

def test_two_char_disc_star_convert_keeps_grapheme_clusters():
    assert PHORCalc.two_char_disc_star_convert("ɹ̠a") == "ɹ̠a"
    assert PHORCalc.two_char_disc_star_tokenize("ɹ̠a")[0] == "ɹ̠"

def test_phor_normalizes_tie_bar_affricate():
    transformed, _ = PHORTransform.apply_ame_transformations_combined("t͡ʃ")
    assert transformed == "tʃ"

def test_phonological_levenshtein_distance_handles_digraphs():
    out = PHORCalc.phonological_levenshtein_distance("tʃ", "dʒ")
    assert "ld" in out
    assert out["lengths"] == (1, 1)

def test_phoneme_distance_error_reports_original_ipa_for_disc_star_symbol():
    with pytest.raises(ValueError, match=r"target 'ɪə' \(DISC\* '7'; U\+026A U\+0259\)"):
        PHORCalc.phoneme_distance("p", "7")