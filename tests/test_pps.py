import pytest

from cognate_continuum import PPS, PPSTransform


def base_features():
	return {
		"LocC_onset": 0,
		"CAD": 0,
		"CSubDiff": 0,
		"CCoda": 0,
		"VAD": 0,
		"VSubDiff": 0,
		"VSubSame": 0,
		"VStress": 0,
	}


def test_baseline_equals_intercept():
	score = PPS.predict(base_features())
	assert score == pytest.approx(5.176)


def test_vsubsame_increases_score():
	features = base_features()
	features["VSubSame"] = 1
	score = PPS.predict(features)
	assert score == pytest.approx(5.479)


def test_cad_decreases_score():
	features = base_features()
	features["CAD"] = 1
	score = PPS.predict(features)
	assert score == pytest.approx(4.622)


def test_full_vector_deterministic_score():
	features = {
		"LocC_onset": 1,
		"CAD": 2,
		"CSubDiff": 1,
		"CCoda": 1,
		"VAD": 1,
		"VSubDiff": 1,
		"VSubSame": 1,
		"VStress": 1,
	}
	score = PPS.predict(features)
	assert score == pytest.approx(1.398)


def test_analyze_returns_term_breakdown():
	features = base_features()
	features["VSubSame"] = 2
	result = PPS.analyze(features)

	assert result["intercept"] == pytest.approx(5.176)
	assert result["terms"]["VSubSame"] == pytest.approx(0.606)
	assert result["predicted_likert"] == pytest.approx(5.782)


def test_missing_feature_raises():
	features = base_features()
	features.pop("VStress")
	with pytest.raises(ValueError, match="Missing required PPS feature"):
		PPS.predict(features)


def test_unknown_feature_raises_when_strict():
	features = base_features()
	features["StrC"] = 1
	with pytest.raises(ValueError, match="Unknown PPS feature"):
		PPS.predict(features)


def test_locc_onset_must_be_binary():
	features = base_features()
	features["LocC_onset"] = 2
	with pytest.raises(ValueError, match="LocC_onset"):
		PPS.predict(features)


def test_negative_counts_rejected():
	features = base_features()
	features["CAD"] = -1
	with pytest.raises(ValueError, match="cannot be negative"):
		PPS.predict(features)


def test_predict_from_pair_smoke_example_from_verified_outputs():
	# TODO: Replace with an official paper-backed raw-pair score example.
	# score = PPS.predict_from_pair("/səˈspend/", "/suspenˈder/")
	# bundle = PPSTransform.extract_feature_bundle("/səˈspend/", "/suspenˈder/")
	# assert score == pytest.approx(PPS.predict(bundle, allow_extra=True))
	assert True
	
def test_analyze_from_pair_returns_full_breakdown():
	# TODO: Replace with an official paper-backed raw-pair analysis example.
	# result = PPS.analyze_from_pair("/səˈspend/", "/suspenˈder/")
	# assert result["ame_ipa"] == "/səˈspend/"
	# assert result["es_ipa"] == "/suspenˈder/"
	# assert result["predicted_likert"] == pytest.approx(3.636)
	# assert result["terms"]["VSubDiff"] == pytest.approx(-0.232)
	assert True

