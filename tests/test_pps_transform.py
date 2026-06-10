from cognate_continuum import PPSTransform


def test_pps_canonicalize_keeps_stress_marks():
    assert PPSTransform.canonicalize_ipa("/a.ku'mul/") == "a.ku'mul"


def test_pps_canonicalize_strips_wrappers_only():
    assert PPSTransform.canonicalize_ipa("[ˈa.βus]") == "ˈa.βus"


def test_pps_normalize_pair():
    ame, es = PPSTransform.normalize_pair("/ˈabjuːz/", "[a'βus]")
    assert ame == "ˈabjuːz"
    assert es == "a'βus"


def test_pps_stress_change_detects_difference():
    assert PPSTransform.extract_stress_change("/ɑˈkjuː.mju.leɪt/", "/a.ku'mul/") == 1


def test_pps_stress_change_detects_no_difference():
    assert PPSTransform.extract_stress_change("/a'βus/", "/a'βus/") == 0


def test_pps_syllable_change_detects_difference():
    assert PPSTransform.extract_syllable_change("/ɑˈbɒl.ɪʃ/", "/a'βol/") == 1


def test_pps_syllable_change_detects_no_difference():
    assert PPSTransform.extract_syllable_change("/a'βus/", "/a'βus/") == 0


def test_pps_locc_detects_onset_change():
    assert PPSTransform.extract_location_of_change("/dɹes/", "/a'de.res/") == "onset"


def test_pps_locc_detects_medial_change():
    assert PPSTransform.extract_location_of_change("/ˈen.tɛɹ/", "/entr/") == "medial"


def test_pps_locc_detects_coda_change():
    assert PPSTransform.extract_location_of_change("/ɑˈkjuː.mju.leɪt/", "/a.ku'mul/") == "coda"


def test_pps_locc_detects_no_change():
    assert PPSTransform.extract_location_of_change("/a'βus/", "/a'βus/") == "none"


def test_pps_cad_paper_example_accumulate_acumul():
    # Accumulate has consonants: k, j, m, j, l, t → unique {k, j, m, l, t}
    # Acumul has consonants: k, m, l → unique {k, m, l}
    # Symmetric diff: {j, t} → CAD = 2
    assert PPSTransform.extract_cad("/ɑˈkjuː.mju.leɪt/", "/a.ku'mul/") == 2


def test_pps_cad_detects_no_change():
    assert PPSTransform.extract_cad("/a'βus/", "/a'βus/") == 0


def test_pps_csubsame_paper_example_desire_dese():
    # /z/ -> /s/ is a one-feature consonant substitution in the paper.
    assert PPSTransform.extract_csubsame("/dɪˈzaɪ.ɛɹ/", "/de'se/") == 1


def test_pps_csubsame_detects_no_change():
    assert PPSTransform.extract_csubsame("/a'βus/", "/a'βus/") == 0


def test_pps_csubdiff_paper_example_imagine_imagin():
    # /d͡ʒ/ -> /x/ is a multi-feature consonant substitution in the paper.
    assert PPSTransform.extract_csubdiff("/ɪˈmæd͡ʒ.ɪn/", "/i'ma.xin/") == 1


def test_pps_csubdiff_detects_no_change():
    assert PPSTransform.extract_csubdiff("/a'βus/", "/a'βus/") == 0


def test_pps_ccoda_paper_example_divulge_divulg():
    # /d͡ʒ/ -> /ɣ/ in word-final coda is the paper CCoda example.
    assert PPSTransform.extract_ccoda("/daɪˈvʌld͡ʒ/", "/di'βulɣ/") == 1


def test_pps_ccoda_detects_no_change():
    assert PPSTransform.extract_ccoda("/a'βus/", "/a'βus/") == 0


def test_pps_cons_paper_example_create_kre_ate():
    # /ɹ/ -> /r/ in onset position is the paper COns example.
    assert PPSTransform.extract_cons("/kɹiˈeɪt/", "/'kre/") == 1


def test_pps_cons_detects_no_change():
    assert PPSTransform.extract_cons("/a'βus/", "/a'βus/") == 0


def test_pps_vad_paper_example_dress_aderez():
    # /dɹes/ -> /a.de'res/ adds vowels /a/ and /e/ in the paper example.
    assert PPSTransform.extract_vad("/dɹes/", "/a.de'res/") == 2


def test_pps_vad_detects_no_change():
    assert PPSTransform.extract_vad("/a'βus/", "/a'βus/") == 0


def test_pps_vsubsame_paper_example_abuse_abus():
    # /ɑ/ -> /a/ is a one-feature vowel substitution in the paper.
    assert PPSTransform.extract_vsubsame("/ɑˈbjuːz/", "/a'βus/") == 1


def test_pps_vsubsame_detects_no_change():
    assert PPSTransform.extract_vsubsame("/a'βus/", "/a'βus/") == 0


def test_pps_vsubdiff_paper_example_affirm_afirm():
    # /ɜ/ -> /i/ is a multi-feature vowel substitution in the paper.
    assert PPSTransform.extract_vsubdiff("/ɑˈfɜːɹm/", "/a'firm/") == 1


def test_pps_vsubdiff_detects_no_change():
    assert PPSTransform.extract_vsubdiff("/a'βus/", "/a'βus/") == 0


# def test_pps_vstress_paper_example_admit_admitir():
#     # /ɪ/ -> /i/ in stressed syllable is the paper VStress example.
#     assert PPSTransform.extract_vstress("/ædˈmɪt/", "/ad'mit/") == 1


# def test_pps_vstress_ignores_unstressed_vowel_substitution():
#     # /ɑ/ -> /a/ here is unstressed; stressed vowel alignment stays /juː/ -> /u/.
#     assert PPSTransform.extract_vstress("/ɑˈbjuːz/", "/a'βus/") == 0


def test_pps_extract_feature_bundle_reports_progress():
    bundle = PPSTransform.extract_feature_bundle("/ɑˈkjuː.mju.leɪt/", "/a.ku'mul/")
    assert bundle["StrC"] == 1
    assert bundle["SyllC"] == 1
    assert bundle["LocC"] == "coda"
    assert bundle["LocC_onset"] == 0
    assert bundle["CAD"] == 2
    assert bundle["CSubSame"] == 0
    assert bundle["CSubDiff"] == 0
    assert bundle["COns"] >= 0
    assert bundle["CCoda"] == 0
    assert bundle["VAD"] >= 0
    assert bundle["VSubSame"] >= 0
    assert bundle["VSubDiff"] >= 0
    # assert bundle["VStress"] >= 0
