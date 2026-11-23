"""
backend.modules.calculations.pps_calc

Perceived Phonological Similarity (PPS) score calculator.

Implements the linear model documented in reference/pps-ref.md.
This module intentionally expects pre-coded feature counts/flags and does
not attempt automatic feature extraction from raw IPA.
"""

from typing import Any, Mapping

class PPSRegression:
	"""Deterministic PPS formula engine with strict input validation."""

	INTERCEPT = 5.4484

	COEFFICIENTS = {
		"LocC_onset": -0.4671,
		"CAD": -0.5505,
		"CSubDiff": -0.7637,
		"CCoda": -0.1456,
		"VAD": -0.3224,
		"VSubDiff": -0.2430,
		"VSubSame": 0.2977,
	}

	REQUIRED_FEATURES = tuple(COEFFICIENTS.keys())

	@staticmethod
	def _coerce_numeric(name: str, value: Any) -> float:
		if isinstance(value, bool):
			return float(value)
		if isinstance(value, (int, float)):
			return float(value)
		raise ValueError(f"Feature '{name}' must be numeric (int/float/bool)")

	@staticmethod
	def validate_features(features: Mapping[str, Any], allow_extra: bool = False) -> dict[str, float]:
		"""
		Validate and normalize PPS feature inputs.

		Required keys:
		LocC_onset, CAD, CSubDiff, CCoda, VAD, VSubDiff, VSubSame
		"""
		if not isinstance(features, Mapping):
			raise ValueError("features must be a mapping/dict")

		# check if any feats are missing
		missing = [k for k in PPSRegression.REQUIRED_FEATURES if k not in features]
		if missing:
			raise ValueError(f"Missing required PPS feature(s): {', '.join(missing)}")

		# check for extra feats
		if not allow_extra:
			extra = [k for k in features.keys() if k not in PPSRegression.REQUIRED_FEATURES]
			if extra:
				raise ValueError(f"Unknown PPS feature(s): {', '.join(extra)}")

		# ensure numeric feats
		normalized: dict[str, float] = {}
		for key in PPSRegression.REQUIRED_FEATURES:
			normalized[key] = PPSRegression._coerce_numeric(key, features[key])

		# LocC_onset is a dummy variable and must be binary.
		if normalized["LocC_onset"] not in (0.0, 1.0):
			raise ValueError("Feature 'LocC_onset' must be 0/1 (or bool)")

		# Count-like features cannot be negative.
		for key in (
			"CAD",
			"CSubDiff",
			"CCoda",
			"VAD",
			"VSubDiff",
			"VSubSame",
			# "VStress",
		):
			if normalized[key] < 0:
				raise ValueError(f"Feature '{key}' cannot be negative")

		return normalized

	@staticmethod
	def predict(features: Mapping[str, Any], allow_extra: bool = False) -> float:
		"""Return the PPS predicted Likert score as a continuous float."""
		norm = PPSRegression.validate_features(features, allow_extra=allow_extra)
		score = PPSRegression.INTERCEPT
		for key, coef in PPSRegression.COEFFICIENTS.items():
			score += coef * norm[key]
		return score

	@staticmethod
	def predict_from_pair(ame_ipa: str, es_ipa: str) -> float:
		"""Extract PPS features from an IPA pair and return the predicted score."""
		from ..transformations import PPSTransform

		bundle = PPSTransform.extract_feature_bundle(ame_ipa, es_ipa)
		return PPSRegression.predict(bundle, allow_extra=True)

	@staticmethod
	def analyze_from_pair(ame_ipa: str, es_ipa: str) -> dict[str, Any]:
		"""Return the full PPS analysis for a raw IPA pair."""
		from ..transformations import PPSTransform

		bundle = PPSTransform.extract_feature_bundle(ame_ipa, es_ipa)
		analysis = PPSRegression.analyze(bundle, allow_extra=True)
		analysis["ame_ipa"] = ame_ipa
		analysis["es_ipa"] = es_ipa
		return analysis

	@staticmethod
	def analyze(features: Mapping[str, Any], allow_extra: bool = False) -> dict[str, Any]:
		"""Return PPS score with full term breakdown for debugging/reporting."""
		norm = PPSRegression.validate_features(features, allow_extra=allow_extra)
		terms: dict[str, float] = {}
		for key, coef in PPSRegression.COEFFICIENTS.items():
			terms[key] = coef * norm[key]

		score = PPSRegression.INTERCEPT + sum(terms.values())
		return {
			"predicted_likert": score,
			"intercept": PPSRegression.INTERCEPT,
			"coefficients": dict(PPSRegression.COEFFICIENTS),
			"features": norm,
			"terms": terms,
		}

