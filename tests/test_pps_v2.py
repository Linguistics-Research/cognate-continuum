from cognate_continuum.calculations.pps_v2_calc import PPS_v2


def test_pps_v2_simple_run_returns_values():
    res = PPS_v2.pps_feat_extract("[həˈloʊ]", "/ˈola/")

    assert res is not None
    assert res.total_feats is not None
    assert isinstance(res.split_feats, list)
    assert isinstance(res.alignment, list)
    assert isinstance(res.norm_ame_ipa, str)
    assert isinstance(res.norm_es_ipa, str)

    # model_output should be present (the stub)
    assert isinstance(res.model_output, dict)
    # keys should exist
    for k in [
        "cons_voicing_matches",
        "vow_manner_matches",
        "deletion_or_addition",
    ]:
        assert k in res.model_output
