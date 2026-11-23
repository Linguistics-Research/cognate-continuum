import pytest

from cognate_continuum import PPSRegression, PPSTransform


def base_features():
	return {
		"LocC_onset": 0,
		"CAD": 0,
		"CSubDiff": 0,
		"CCoda": 0,
		"VAD": 0,
		"VSubDiff": 0,
		"VSubSame": 0,
		# "VStress": 0,
	}


def test_missing_feature_raises():
	features = base_features()
	features.pop("VSubSame")
	with pytest.raises(ValueError, match="Missing required PPS feature"):
		PPSRegression.predict(features)


def test_unknown_feature_raises_when_strict():
	features = base_features()
	features["StrC"] = 1
	with pytest.raises(ValueError, match="Unknown PPS feature"):
		PPSRegression.predict(features)


def test_locc_onset_must_be_binary():
	features = base_features()
	features["LocC_onset"] = 2
	with pytest.raises(ValueError, match="LocC_onset"):
		PPSRegression.predict(features)


def test_negative_counts_rejected():
	features = base_features()
	features["CAD"] = -1
	with pytest.raises(ValueError, match="cannot be negative"):
		PPSRegression.predict(features)


def test_predict_from_pair_smoke_example_from_verified_outputs():
	score = PPSRegression.predict_from_pair("/ɑˈkjuː.mju.leɪt/", "/a.ku'mul/")
	bundle = PPSTransform.extract_feature_bundle("/ɑˈkjuː.mju.leɪt/", "/a.ku'mul/")

	assert score == pytest.approx(PPSRegression.predict(bundle, allow_extra=True))
	
def test_analyze_from_pair_returns_full_breakdown():
	result = PPSRegression.analyze_from_pair("/ɑˈkjuː.mju.leɪt/", "/a.ku'mul/")

	assert result["ame_ipa"] == "/ɑˈkjuː.mju.leɪt/"
	assert result["es_ipa"] == "/a.ku'mul/"
	assert result["features"]["CAD"] == 1.0
	assert result["features"]["VAD"] == 1.0
	assert result["features"]["VSubSame"] == 3.0
	assert result["features"]["VSubDiff"] == 0.0
	assert result["terms"]["VSubDiff"] == pytest.approx(0.0)
