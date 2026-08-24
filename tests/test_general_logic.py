from dataclasses import dataclass

def test_frozenset_compare():
	assert frozenset(['a', 'b']) == frozenset(['b', 'a'])

class test_data:
	@dataclass
	class pps_v2_feats:
		cons_voicing_matches: int = 0
		cons_place_matches: int = 0
		cons_manner_matches: int = 0
		vow_roundness_matches: int = 0
		vow_place_matches: int = 0 
		vow_manner_matches: int = 0
		vow_tense_matches: int = 0
		cons_voicing_diff: int = 0
		cons_place_diff: int = 0
		cons_manner_diff: int = 0
		vow_roundness_diff: int = 0
		vow_place_diff: int = 0 
		vow_manner_diff: int = 0
		vow_tense_diff: int = 0
		diphthongs_to_monothong: int = 0
		deletion_or_addition: int = 0

def test_dataclasses():
	feats_count = test_data.pps_v2_feats()
	token_feat_counts = []
	# token_feat_counts[0] = test_data.pps_v2_feats()
	# manner
	# feats_count.vow_manner_matches=+1 and token_feat_counts[0].vow_manner_matches=+2 if True else feats_count.vow_manner_diff=+1 and token_feat_counts.vow_manner_matches=+1
	# place
	if False: 
		feats_count.vow_place_matches = feats_count.vow_place_matches+1
	else:
		feats_count.vow_place_diff=+1
	# assert feats_count.vow_manner_matches == 1 and token_feat_counts[0].vow_manner_matches == 2
	assert feats_count.vow_place_diff == 1

def test_alignment():
	from cognate_continuum import PPS_v2
	assert "needs manual check" != PPS_v2.align_segments("əbalɪʃ", "aβol")
	assert  "needs manual check" != PPS_v2.align_segments("dɪskɹɪməneɪt",	"diskrimin")