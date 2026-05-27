"""
backend.modules.scrape.freedictionary_scrape
"""

import requests
from bs4 import BeautifulSoup
from ..transformations import PHORTransform as tr
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_fixed

class ScrapeFreeDictionary:
	"""
	Web scraping utils for thefreedictionary (Spanish and English)
	"""
	@staticmethod
	@retry(stop=stop_after_attempt(6), wait=wait_fixed(2), retry=retry_if_exception_type(requests.exceptions.RequestException))
	def thefreedicitionary_es_scrape(word: str):
		'''
		Scrape Free Dictionary
		Params:
			word = string
		Return:
			Dict
		'''
		base_url = r"https://es.thefreedictionary.com"
		headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/76.0.3809.100 Safari/537.36', "cookie": "CONSENT=YES+cb.20230531-04-p0.en+FX+908"}
		word_url = f'{base_url}/{word}'

		# Request content, handling possible request expections
		try:
			result = requests.get(word_url, headers=headers).text
		except requests.exceptions.Timeout:
			return {
				"valid": None,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": "ERR",
				"error": "Connection timeout"
			}
		except requests.exceptions.TooManyRedirects:
			return {
				"valid": None,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": "ERR",
				"error": "Bad URL"
			}
		except requests.exceptions.RequestException as e:
			return {
				"valid": None,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": "ERR",
				"error": "Lost connection"
			}

		# Parse the requested html test and get content div
		doc = BeautifulSoup(result, 'html.parser')
		if doc is None:
			# print("doc was none !!!!")
			return {
				"valid": False,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": None
			}

		content = doc.find('div', class_='content-holder')
		if content is None:
			# print("content was none !!!!!!!!!!!")
			content = doc

		# Catch if word is not in the dict (div id="didYouMean")
		if(content.find('div', id='didYouMean')):
			# print("didYouMean ??????????")
			return {
				"valid": True,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": None
			}

		# Otherwise, fetch the pronuciation and transform
		ipa_text = content.find("span", class_="pron")

		if ipa_text == None:
			# print("ipa was none !!!!!!!!!!!")
			return {
				"valid": True,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": None
			}

		base_ipa = ipa_text.text
		print("ipa text", base_ipa)
		transformed_ipa = tr.apply_es_transformations(base_ipa)

		# Fetch exit
		return {
			"valid": True,
			"word": word,
			"base_ipa": base_ipa,
			"transformed_ipa": transformed_ipa
		}
	
	@staticmethod
	@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
	def thefreedicitionary_ame_scrape(word: str):
		'''
		Scrape Free Dictionary
		Params:
			word = string
		Return:
			Dict
		'''
		base_url = r"https://thefreedictionary.com/"
		word_url = f'{base_url}/{word}'

		# Request content, handling possible request expections
		try:
			result = requests.get(word_url).text
		except requests.exceptions.Timeout:
			return {
				"valid": None,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": "ERR",
				"error": "Connection timeout"
			}
		except requests.exceptions.TooManyRedirects:
			return {
				"valid": None,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": "ERR",
				"error": "Bad URL"
			}
		except requests.exceptions.RequestException as e:
			return {
				"valid": None,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": "ERR",
				"error": "Lost connection"
			}

		# Parse the requested html test and get content div
		doc = BeautifulSoup(result, 'html.parser')
		content = doc.find('div', class_='content-holder')
		if content is None:
			return {
				"valid": True,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": None
			}

		# Catch if word is not in the dict (div id="didYouMean")
		if(content.find('div', id='didYouMean')):
			return {
				"valid": True,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": None
			}

		# Otherwise, fetch the pronuciation and transform
		ipa_text = content.find("span", class_="pron")

		if ipa_text == None:
			return {
				"valid": True,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": None
			}

		ipa_text  = ipa_text.text
		transformed_ipa = tr.apply_ame_transformations(ipa_text)

		# Fetch exit
		return {
			"valid": True,
			"word": word,
			"base_ipa": ipa_text,
			"transformed_ipa": transformed_ipa
		}