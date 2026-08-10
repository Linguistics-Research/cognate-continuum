from cognate_continuum.calculations.pps_v2_calc import PPS_v2


def test_pps_v2_returns_structure():
    """Call pps_feat_extract with example IPA strings and verify structure."""
    res = PPS_v2.pps_feat_extract("[həˈloʊ]", "/ˈola/")

    assert res is not None
    assert hasattr(res, "total_feats")
    assert hasattr(res, "split_feats")
    assert hasattr(res, "norm_ame_ipa")
    assert hasattr(res, "norm_es_ipa")
    assert hasattr(res, "alignment")

    assert isinstance(res.split_feats, list)
    assert isinstance(res.alignment, list)
    assert isinstance(res.norm_ame_ipa, str)
    assert isinstance(res.norm_es_ipa, str)

    # total_feats should be the feats dataclass
    assert type(res.total_feats).__name__ == "pps_v2_feats"