from cognate_continuum import ScrapeOEDLearners, ScrapeFreeDictionary, ScrapeWiktionary
import cognate_continuum.scrape.wiktionary as wiktionary_module

# oed learners web scrape
# ipa fetch test
def scrape_oed_learner_ipa(word: str):
    return ScrapeOEDLearners.oed_learners_ame_pos_scrape(word=word, pos="adjective")

def test_scrape_oed_learner():
    assert scrape_oed_learner_ipa("cognate").get("base_ipa") == "/ˈkɑːɡneɪt/"

# fetch + transform test
def scrape_oed_learner_tr(word: str):
    return ScrapeOEDLearners.oed_learners_ame_pos_scrape(word=word, pos="adjective")

def test_scrape_oed_learner_tr():
    assert scrape_oed_learner_ipa("cognate").get("transformed_ipa") != None

# es thefreedictionary web scrape ipa
def scrape_es_thefreedictionary_ipa(word: str):
    return ScrapeFreeDictionary.thefreedicitionary_es_scrape(word=word)

def test_scrape_es_thefreedictionary_ipa():
    assert scrape_es_thefreedictionary_ipa("gracias").get("base_ipa") == "'gɾaθjas"


def test_wiktionary_es_scrape_prefers_no_seseante_ipa(monkeypatch):
    html = """
    <div class="mw-heading mw-heading2">
        <h2 id="Español"><span id="es" class="headline-lang"></span>Español</h2>
    </div>
    <table class="pron-graf">
        <tr><td><b>seseante</b> (AFI)</td><td>[ˈgɾasjas]</td></tr>
        <tr>
            <td><b>no seseante</b> (AFI)</td>
            <td>[ˈgɾaθjas] <span class="ext-phonos">ⓘ</span></td>
        </tr>
    </table>
    """

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"parse": {"title": "gracias", "text": html}}

    def fake_get(*_args, **_kwargs):
        return FakeResponse()

    monkeypatch.setattr(wiktionary_module.requests, "get", fake_get)

    result = ScrapeWiktionary.wiktionary_es_scrape("gracias")

    assert result["valid"] is True
    assert result["word"] == "gracias"
    assert result["base_ipa"] == "[ˈgɾaθjas]"
    assert result["regional_ipa"] == {
        "latin_american": "[ˈgɾasjas]",
        "spain": "[ˈgɾaθjas]",
    }
    assert result["transformed_ipa"] is not None


def test_wiktionary_es_scrape_returns_empty_result_for_missing_page(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"error": {"code": "missingtitle"}}

    def fake_get(*_args, **_kwargs):
        return FakeResponse()

    monkeypatch.setattr(wiktionary_module.requests, "get", fake_get)

    result = ScrapeWiktionary.wiktionary_es_scrape("not-a-real-word")

    assert result["valid"] is False
    assert result["base_ipa"] is None
    assert result["transformed_ipa"] is None


def test_wiktionary_generic_pronunciation_defaults_to_latin_american():
    html = """
    <div class="mw-heading mw-heading2">
        <h2 id="Español"><span id="es" class="headline-lang"></span>Español</h2>
    </div>
    <table class="pron-graf">
        <tr><td>Pronunciación (AFI)</td><td>[ˈgɾasjas]</td></tr>
    </table>
    """

    assert ScrapeWiktionary._extract_spanish_ipa_variants(html) == {
        "latin_american": "[ˈgɾasjas]",
    }
