"""
backend.modules.scrape.wiktionary

Spanish pronunciation scraping through the Wikimedia Action API.
"""

import os
import re
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_fixed

from ..transformations import PHORTransform as tr

class ScrapeWiktionary:
    """
    Web scraping utils for Wiktionary (Spanish) using the API 
    """
    API_URL = "https://es.wiktionary.org/w/api.php"
    PAGE_URL = "https://es.wiktionary.org/wiki/{word}"
    DEFAULT_TIMEOUT_SECONDS = 10
    DEFAULT_USER_AGENT = (
        "CongateContinuumDashboard/0.1 "
        "(local development; set WIKTIONARY_USER_AGENT for deployment contact)"
    )
    IPA_PATTERN = re.compile(r"(\[[^\[\]]+\]|/[^/]+/)")

    @staticmethod
    def wiktionary_es_scrape(word: str):
        """
        Fetch Spanish IPA from es.wiktionary.org and return the same shape as
        the existing scrape modules.
        """
        if not isinstance(word, str) or not word.strip():
            return ScrapeWiktionary._empty_result(word, valid=False)

        cleaned_word = word.strip()

        try:
            payload = ScrapeWiktionary._fetch_parse_payload(cleaned_word)
        except requests.exceptions.Timeout:
            return ScrapeWiktionary._error_result(cleaned_word, "Connection timeout")
        except requests.exceptions.TooManyRedirects:
            return ScrapeWiktionary._error_result(cleaned_word, "Bad URL")
        except requests.exceptions.RequestException:
            return ScrapeWiktionary._error_result(cleaned_word, "Lost connection")
        except ValueError:
            return ScrapeWiktionary._error_result(cleaned_word, "Invalid JSON response")

        if payload.get("error"):
            return ScrapeWiktionary._empty_result(cleaned_word, valid=False)

        parse = payload.get("parse", {})
        html = parse.get("text")
        if not isinstance(html, str) or not html.strip():
            return ScrapeWiktionary._empty_result(cleaned_word)

        regional_ipa = ScrapeWiktionary._extract_spanish_ipa_variants(html)
        base_ipa = regional_ipa.get("spain") or ScrapeWiktionary._extract_spanish_ipa(html)
        if base_ipa is None:
            return ScrapeWiktionary._empty_result(cleaned_word)

        return {
            "valid": True,
            "word": parse.get("title", cleaned_word),
            "base_ipa": base_ipa,
            "regional_ipa": regional_ipa,
            "transformed_ipa": tr.apply_es_transformations(base_ipa),
            "source": "wiktionary",
            "source_url": ScrapeWiktionary.PAGE_URL.format(
                word=quote(cleaned_word.replace(" ", "_"))
            ),
        }

    @staticmethod
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_fixed(2),
        retry=retry_if_exception_type(requests.exceptions.RequestException),
        reraise=True,
    )
    def _fetch_parse_payload(word: str):
        response = requests.get(
            ScrapeWiktionary.API_URL,
            params={
                "action": "parse",
                "page": word,
                "prop": "text",
                "redirects": "1",
                "format": "json",
                "formatversion": "2",
            },
            headers=ScrapeWiktionary._headers(),
            timeout=ScrapeWiktionary.DEFAULT_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return response.json()

    @staticmethod
    def _headers():
        return {
            "Accept": "application/json",
            "User-Agent": os.getenv(
                "WIKTIONARY_USER_AGENT",
                ScrapeWiktionary.DEFAULT_USER_AGENT,
            ),
        }

    @staticmethod
    def _extract_spanish_ipa(html: str) -> str | None:
        document = BeautifulSoup(html, "html.parser")
        spanish_section = ScrapeWiktionary._spanish_section(document)
        if spanish_section is None:
            return None

        candidates = []
        for table in spanish_section.select("table.pron-graf"):
            candidates.extend(ScrapeWiktionary._ipa_candidates_from_table(table))

        if not candidates:
            return None

        candidates.sort(key=lambda candidate: candidate[0])
        return candidates[0][2]

    @staticmethod
    def _extract_spanish_ipa_variants(html: str) -> dict[str, str]:
        document = BeautifulSoup(html, "html.parser")
        spanish_section = ScrapeWiktionary._spanish_section(document)
        if spanish_section is None:
            return {}

        candidates = []
        for table in spanish_section.select("table.pron-graf"):
            candidates.extend(ScrapeWiktionary._ipa_candidates_from_table(table))

        variants: dict[str, str] = {}
        generic_candidates = []
        for rank, label, ipa in candidates:
            normalized_label = label.casefold()
            if "no seseante" in normalized_label:
                variants.setdefault("spain", ipa)
            elif "seseante" in normalized_label:
                variants.setdefault("latin_american", ipa)
            else:
                generic_candidates.append((rank, ipa))

        if generic_candidates:
            generic_candidates.sort(key=lambda candidate: candidate[0])
            generic_ipa = generic_candidates[0][1]
            variants.setdefault("latin_american", generic_ipa)

        return variants

    @staticmethod
    def _spanish_section(document: BeautifulSoup) -> BeautifulSoup | None:
        heading_marker = document.find(id="es")
        heading = heading_marker.find_parent("h2") if heading_marker else None
        if heading is None:
            heading = document.find("h2", id="Español")
        if heading is None:
            heading = document.find(
                lambda tag: tag.name == "h2"
                and tag.get_text(" ", strip=True).startswith("Español")
            )
        if heading is None:
            return None

        heading_container = heading.find_parent(
            lambda tag: tag.name == "div" and "mw-heading2" in tag.get("class", [])
        )
        if heading_container is None:
            heading_container = heading

        section_nodes = []
        for sibling in heading_container.find_next_siblings():
            if ScrapeWiktionary._is_next_language_heading(sibling):
                break
            section_nodes.append(str(sibling))

        if not section_nodes:
            return None

        return BeautifulSoup("".join(section_nodes), "html.parser")

    @staticmethod
    def _is_next_language_heading(tag) -> bool:
        if tag.name == "h2":
            return True
        if tag.name != "div":
            return False
        classes = tag.get("class", [])
        return "mw-heading2" in classes

    @staticmethod
    def _ipa_candidates_from_table(table):
        candidates = []

        for row in table.find_all("tr"):
            cells = row.find_all("td", recursive=False)
            if len(cells) < 2:
                continue

            label = cells[0].get_text(" ", strip=True).lower()
            if "afi" not in label and "pronunci" not in label:
                continue

            ipa = ScrapeWiktionary._extract_ipa_from_cell(cells[1])
            if ipa is None:
                continue

            candidates.append((ScrapeWiktionary._pronunciation_rank(label), label, ipa))

        return candidates

    @staticmethod
    def _extract_ipa_from_cell(cell) -> str | None:
        cell = BeautifulSoup(str(cell), "html.parser")
        for noisy_node in cell.select(".ext-phonos, sup, style"):
            noisy_node.decompose()

        text = cell.get_text(" ", strip=True)
        match = ScrapeWiktionary.IPA_PATTERN.search(text)
        return match.group(1).strip() if match else None

    @staticmethod
    def _pronunciation_rank(label: str) -> int:
        if "no seseante" in label:
            return 0
        if "seseante" in label:
            return 1
        if "pronunci" in label and "afi" in label:
            return 2
        if "afi" in label:
            return 3
        return 4

    @staticmethod
    def _empty_result(word: str, valid: bool = True):
        return {
            "valid": valid,
            "word": word,
            "base_ipa": None,
            "regional_ipa": {},
            "transformed_ipa": None,
            "source": "wiktionary",
        }

    @staticmethod
    def _error_result(word: str, error: str):
        return {
            "valid": None,
            "word": word,
            "base_ipa": None,
            "regional_ipa": {},
            "transformed_ipa": "ERR",
            "error": error,
            "source": "wiktionary",
        }
