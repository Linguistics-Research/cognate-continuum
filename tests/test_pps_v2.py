from cognate_continuum.calculations.pps_v2_calc import PPS_v2


def test_pps_v2_simple_run_returns_values():
    res = PPS_v2.pps_feat_extract("[həˈloʊ]", "/ˈola/")

    assert res is not None
    assert res.total_feats is not None
    assert isinstance(res.split_feats, list)
    assert isinstance(res.alignment, list)
    assert isinstance(res.norm_ame_ipa, str)
    assert isinstance(res.norm_es_ipa, str)

    # model_output should be present (the stub) and be an integer score
    assert isinstance(res.model_output, int)

def test_get_on_list_err():
    res = PPS_v2.pps_feat_extract("olaaaaaaaa", "olaaaaaaaa")
    assert True

def test_diphthong_to_monophthong_ju_vs_u():
    """Ensure a diphthong->monophthong change is detected for /ˈabjuːa/ vs [a'βus]."""
    res = PPS_v2.pps_feat_extract("/ˈabjuːa/", "[a'βus]")

    assert res is not None
    # one diphthong->monothong change should be detected
    assert getattr(res.total_feats, "diphthongs_to_monothong", 0) == 1 # ju to u
    # addition delection check
    assert getattr(res.total_feats, "deletion_or_addition", 0) == 1 # a to s