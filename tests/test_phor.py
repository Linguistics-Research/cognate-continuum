# import pytest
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
    out = PHORCalc.two_char_disc_star_convert("tʃeɪ")
    assert out["disc_star"] == "J1"
    assert out["chars_list"] == ["tʃ", "eɪ"]

def test_two_char_disc_star_convert_keeps_grapheme_clusters():
    out = PHORCalc.two_char_disc_star_convert("ɹ̠a")
    assert out["chars_list"][0] == "ɹ̠"
    assert out["disc_star"].startswith("ɹ̠")

def test_phonological_levenshtein_distance_handles_digraphs():
    out = PHORCalc.phonological_levenshtein_distance("tʃ", "dʒ")
    assert "ld" in out
    assert out["lengths"] == (1, 1)