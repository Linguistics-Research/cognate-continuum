import pytest
from math import isclose
from cognate_continuum import WeberOrden as WO

def test_ordered_pairs_basic():
    # sliding-window bigrams
    assert WO.get_ordered_pairs("cat") == ["ca", "at"]
    assert WO.get_ordered_pairs("a") == []

def test_shared_letters_set():
    # get_shared_letters returns a list (order unspecified). Compare as a set.
    shared = set(WO.get_shared_letters("cat", "act"))
    assert shared == {"c", "a", "t"}

def test_shared_pairs_and_f_count():
    # "cart" and "cat" share the ordered bigram "ca" only
    # get_shared_pairs returns a list (order unspecified), so compare as set
    shared_pairs = set(WO.get_shared_pairs("cat", "cart"))
    assert shared_pairs == {"ca"}
    assert WO.calculate_f("cat", "cart") == 1

def test_calculate_v_was_saw():
    # WAS / SAW -> reversed bigrams: "as" vs "sa" -> V == 2
    assert WO.calculate_v("was", "saw") == 2

def test_gs_self_and_similarity_identity():
    # GS(word, word) should be > 0 and similarity(word, word) == 1.0
    word = "example"
    # test gs
    gs_self = WO.calculate_gs(word, word)
    assert gs_self > 0
    # test sim
    sim = WO.calculate_van_orden_similarity(word, word)
    assert sim == pytest.approx(1.0)

def test_identical_words_return_one():
    # same words return 1
    assert WO.calculate_van_orden_similarity("dog", "dog") == pytest.approx(1.0)

def test_house_horse_f_count():
    # Appendix: HOUSE / HORSE -> F = 2 (pairs of adjacent letters in same order)
    # HOUSE bigrams: ho, ou, us, se
    # HORSE bigrams: ho, or, rs, se
    # shared: ho, se => F = 2
    assert WO.calculate_f("HOUSE", "HORSE") == 2

def test_hohoho_hohohe_f_count():
    # HOHOHO bigrams: ho, oh, ho, oh, ho  -> counts: ho=3, oh=2
    # HOHOHE bigrams: ho, oh, ho, oh, he  -> counts: ho=2, oh=2, he=1
    # shared bigrams:
    #   ho -> min(3,2) = 2
    #   oh -> min(2,2) = 2
    # total F = 2 + 2 = 4
    assert WO.calculate_f("HOHOHO", "HOHOHE") == 4

def test_hoooho_hohohe_f_count():
    # HOOOHO bigrams: ho, oo, oo, oh, ho  -> ho:2, oo:2, oh:1
    # HOHOHE bigrams: ho, oh, ho, oh, he  -> ho:2, oh:2, he:1
    # shared bigrams:
    #   ho -> 2
    #   oh -> 1
    # total F = 3
    assert WO.calculate_f("HOOOHO", "HOHOHE") == 3

def test_oooo_ooooo_f_count():
    # oo, oo, oo  -> oo:3
    # oo, oo, oo, oo -> oo:4
    # shared bigrams: oo -> 3
    # total F = 3
    assert WO.calculate_f("OOOO", "OOOOO") == 3

def test_every_very_f():
    # EVERY bigrams: ev, ve, er, ry
    # VERY  bigrams: ve, er, ry
    # shared bigrams:
    #   ve -> 1
    #   er -> 1
    #   ry -> 1
    # total F = 3
    assert WO.calculate_f("EVERY", "VERY") == 3

def test_every_very_t():
    # Appendix: EVERY / VERY -> F = 3
    # For EVERY / VERY, T = shorter_len / longer_len = 4/5 = 0.8
    assert WO.calculate_t("EVERY", "VERY") == pytest.approx(4/5)

def test_was_saw_v_count():
    # Appendix: WAS / SAW -> v = 2 (pairs of adjacent letters in reverse order)
    # WAS pairs: wa, as
    # SAW pairs: sa, aw
    # reversed matches: wa<->aw and as<->sa => V = 2
    assert WO.calculate_v("WAS", "SAW") == 2


def test_spot_puff_c_count_and_family_funny():
    # Appendix: SPOT / PUFF -> C = 1 (shared single letters)
    assert WO.calculate_c("SPOT", "PUFF") == 1

    # Appendix: FAMILY / FUNNY -> C = 2 
    # FAMILY letters: f,a,m,i,l,y
    # FUNNY letters: f,u,n,n,y  -> shared (as set): f, y => 2
    assert WO.calculate_c("FAMILY", "FUNNY") == 2

def test_meet_meat_gs_and_os():
    # Appendix provides a worked example: MEET vs MEAT, and GS(self) differences.
    # gs and os calculations for meet / meat
    gs_meet_meat = WO.calculate_gs("MEET", "MEAT")
    gs_meat_meat = WO.calculate_gs("MEAT", "MEAT")
    gs_meet_meet = WO.calculate_gs("MEET", "MEET")

    # The appendix gives GS(MEET, MEET) = 1050 and GS(MEAT, MEAT) = 975.
    assert gs_meet_meet == 1050
    assert gs_meat_meat == 975

    # And appendix shows the between value (in the worked OS example) as 700:
    assert gs_meet_meat == 700

    # And OS as (GS_between / GS_self_for_category_exemplar)
    # appendix example: OS = 700 / 975 = 0.7179487179... ~ 0.72
    os_value = WO.calculate_van_orden_similarity("MEAT", "MEET")
    assert os_value == pytest.approx(700/975)