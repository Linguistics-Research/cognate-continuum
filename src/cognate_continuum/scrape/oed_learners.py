"""
backend.modules.scrape.oed_learners
"""
import requests
from bs4 import BeautifulSoup
from ..transformations import PHORTransform as tr
from tenacity import retry, stop_after_attempt, wait_fixed
import re

class ScrapeOEDLearners:
	"""
	Web scraping utils for OED learners (English)
	"""
	@staticmethod
	@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
	def oed_learners_ame_scrape(word: str, pos: str = ""): 
		word_url = f'https://www.oxfordlearnersdictionaries.com/us/definition/english/{word}_1'
		headers = {"User-Agent": "Mozilla/5.0", "cookie": "CONSENT=YES+cb.20230531-04-p0.en+FX+908"}

		print(f"Fetching OED Learners AmE for word: {word} at url: {word_url}")


		# Request content, handling possible request expections
		try:
			result = requests.get(url=word_url, headers=headers).text
		except requests.exceptions.Timeout:
			return {
				"valid": None,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": "ERR",
				"error": "Connection timeout",
				"log": None
			}
		except requests.exceptions.TooManyRedirects:
			return {
				"valid": None,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": "ERR",
				"error": "Bad URL",
				"log": None
			}
		except requests.exceptions.RequestException as e:
			return {
				"valid": None,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": "ERR",
				"error": "Lost connection",
				"log": None
			}

		# Parse the requested html test and get content div
		doc = BeautifulSoup(result, 'html.parser')
		content = doc.find('div', class_='top-container')
		if content is None: 
			return {
				"valid": True,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": None,
				"log": None
			}
		
		# Catch if word is not in the dict (div id="didyoumean")
		if(content.find('div', id='didyoumean')):
			return {
				"valid": True,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": None,
				"log": None
			}
		
		# Catch if wrong content container is found, and reset to doc
		if(content.find("div", class_="phons_n_am") is None):
			content = doc
			
		# Otherwise, fetch the pronuciation and transform
		ipa_section = content.find("div", class_="phons_n_am")
		if ipa_section is None:
			return {
				"valid": True,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": None,
				"log": None
			}
		ipa_text = ipa_section.find("span", class_="phon")

		if ipa_text == None:
			return {
				"valid": True,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": None
			}
		
		ipa_text = ipa_text.text
		transformed_ipa, log = tr.apply_ame_transformations_combined(ipa_text)

		# Fetch exit
		return {
			"valid": True,
			"word": word,
			"base_ipa": ipa_text,
			"transformed_ipa": transformed_ipa,
			"log": log	
		}
	
	@staticmethod
	@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
	def oed_learners_ame_pos_scrape(word: str, pos: str = ""): 
		"""
		Scrape with the part of speach (defaults to verbß)
		"""
		if(word.startswith("https://")):
			word_url = word
		else:
			word_url = f'https://www.oxfordlearnersdictionaries.com/us/definition/english/{word}_1'
		
		pos = pos.lower()

		headers = {"User-Agent": "Mozilla/5.0", "cookie": "CONSENT=YES+cb.20230531-04-p0.en+FX+908"}

		print(f"Fetching OED Learners AmE for word: {word} at url: {word_url}")

		# Request content, handling possible request expections
		try:
			result = requests.get(url=word_url, headers=headers).text
		except requests.exceptions.Timeout:
			return {
				"valid": None,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": "ERR",
				"error": "Connection timeout",
				"log": None
			}
		except requests.exceptions.TooManyRedirects:
			return {
				"valid": None,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": "ERR",
				"error": "Bad URL",
				"log": None
			}
		except requests.exceptions.RequestException as e:
			return {
				"valid": None,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": "ERR",
				"error": "Lost connection",
				"log": None
			}

		# Parse the requested html test and get content div
		doc = BeautifulSoup(result, 'html.parser')
		content = doc.find('div', class_='top-container')
		if content is None: 
			return {
				"valid": True,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": None,
				"log": None
			}
		
		# Catch if word is not in the dict (div id="didyoumean")
		if(content.find('div', id='didyoumean')):
			return {
				"valid": True,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": None,
				"log": None
			}
		
		# Catch if wrong content container is found, and reset to doc
		if(content.find("div", class_="phons_n_am") is None):
			content = doc

		# Otherwise, check the fetched pos
		# if it equals the requested pos, continue 
		print(content.find("span", class_="pos"))
		if content.find("span", class_="pos").text.strip().lower() == pos: # TODO: verify POS as valid before passing in
			pass
		# check the "list-col" class div
		else:
			try:
				print(f"Checking list-col for pos: {pos}")
				list_col = doc.find("ul", class_="list-col")
				if list_col is not None:
					list_col = list_col.find_all("li")
					for item in list_col:
						link = item.find("a")
						# print("Link text:", link)
						span = item.find("span")
						span_text = span.text.strip().lower()
						span_split = re.split(r"\s", span_text)
						# print("Span split:", span_split)
						pos_to_check = span_split[len(span_split) - 1]
						# print(pos_to_check, "vs", pos)

						if pos_to_check == pos:
							word_url = link.get("href")
							# Re-fetch content for new url
							return ScrapeOEDLearners.oed_learners_ame_pos_scrape(word_url, pos)
				# Return if pos not found
				return {
					"valid": True,
					"word": word,
					"base_ipa": None,
					"transformed_ipa": None,
					"log": None
				}
			except Exception as e:
				print("Error checking list-col for pos:", e)
				return {
					"valid": True,
					"word": word,
					"base_ipa": None,
					"transformed_ipa": None,
					"log": None
				}
		
		# Account for if word_url was changed
		word = word_url.split("/")[-1].split("_")[0]
			
		# Otherwise, fetch the pronuciation and transform
		ipa_section = content.find("div", class_="phons_n_am")
		if ipa_section is None:
			return {
				"valid": True,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": None,
				"log": None
			}
		
		ipas = ipa_section.find_all("span", class_="phon")
		strong_form_flag = False
		print(ipas)

		# get strong form if available
		if len(ipas) > 1:
			all_spans = ipa_section.find_all("span")
			for i in range(len(all_spans)):
				if all_spans[i].text.strip().lower() == "strong form":
					for j in range(i+1, len(all_spans)):
						span = all_spans[j]
						if span.name == "span" and "phon" in span.get("class", []):
							ipa_text = span
							strong_form_flag = True
							break
					if not strong_form_flag:
						break			

		if not strong_form_flag:
			ipa_text = ipa_section.find("span", class_="phon")

		if ipa_text == None:
			return {
				"valid": True,
				"word": word,
				"base_ipa": None,
				"transformed_ipa": None
			}
		
		ipa_text = ipa_text.text
		transformed_ipa, log = tr.apply_ame_transformations_combined(ipa_text)

		if strong_form_flag:
			print("Strong form IPA used")
			log.append("Strong form IPA used")

		# Fetch exit
		return {
			"valid": True,
			"word": word,
			"base_ipa": ipa_text,
			"transformed_ipa": transformed_ipa,
			"log": log	
		}
