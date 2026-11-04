import re
from . import HandleIPA
from . import DiscStar

class PHORTransform:

    def apply_ame_transformations_combined(ipa_text):

        log = []
        vowels = 'aeiouəɛæɪʌ216,4%~='
        consonants = 'bdksptJnɫlɹ̠wm_vʒʃzfɡŋðɾrhθ' 
        primary_stresses = ['ˈ', "'"]
        secondary_stress = 'ˌ'
        all_stress = "ˈ'ˌ"

        # Standardize
        modified = HandleIPA.standardize_ipa(ipa_text)
        modified = modified.replace('t͡ʃ', 'tʃ').replace('d͡ʒ', 'dʒ')
        
        # Remove ':' 
        if ":" in modified or "ː" in modified:
            before = modified
            modified = modified.replace(":", "")
            modified = modified.replace("ː", "")
            log.append("Removal of marks : and ː") if before != modified else None

        # Disc star convert before flap !!!
        modified = DiscStar.convert(modified)

        # Replace t or d between vowels with flap ɾ 
        log_msg = "Replace t or d between vowels with flap ɾ"
        before = modified

        # FLAP VOWELS
        pattern = re.compile(
            fr"(?<![{all_stress}])"         # not preceded by a stress char
            fr"([{vowels}])"                # group 1: left vowel
            fr"([td])"                      # group 2: t or d (to replace)
            fr"([{vowels}])"                # group 3: right vowel
            fr"(?![{all_stress}])"          # not followed by a stress char
        )

        def replace_with_flap(m: re.Match) -> str:
            left_vowel = m.group(1)
            right_vowel = m.group(3)
            return left_vowel + "ɾ" + right_vowel

        modified = pattern.sub(replace_with_flap, modified)

        log.append(log_msg) if before != modified else None

        # Replace e 
        log_msg = "e -> ɛ / C_C (flap consonants)"
        before = modified

        # FLAP CONSONANTS p1 
        pattern = re.compile(
            fr"([{consonants}])"                # group 1
            fr"([e])"                           # group 2: to replace
            fr"([{consonants}])"                # group 3
        )

        def replace_with_flap(m: re.Match) -> str:
            left_vowel = m.group(1)
            right_vowel = m.group(3)
            return left_vowel + "ɛ" + right_vowel

        modified = pattern.sub(replace_with_flap, modified)

        log.append(log_msg) if before != modified else None

        # first char replace
        # FLAP CONSONANTS
        # e -> ɛ / #_C
        log_msg = "e -> ɛ / #_C (no stress before or after)"
        before = modified
        pattern = re.compile(
            fr"^(all_stress)"             # group 1: stress char
            fr"(e)"                       # group 2: to replace
            fr"([{consonants}])"          # group 3: consonant
            fr"(?![{all_stress}])"        # not followed by a stress char
        )
        def replace_with_flap(m: re.Match) -> str:
            left_side = m.group(1)
            right_side = m.group(3)
            return left_side + "ɛ" + right_side
        modified = pattern.sub(replace_with_flap, modified)
        log.append(log_msg) if before != modified else None

        # disc star revert after flap !!!
        modified = DiscStar.revert(modified)

        # ɪˈnu -> əˈnu / #_
        log_msg = "ɪˈnu -> əˈnu / #_"
        for primary_stress in primary_stresses:
            if modified.startswith(f'ɪ{primary_stress}nu'):
                modified = f'ə{primary_stress}nu' + modified[len(f'ɪ{primary_stress}nu'):]
                log.append(log_msg)
        
        # Remove stress marks
        log_msg = ("Removal of stress marks")
        before = modified
        for primary_stress in primary_stresses:
            modified = modified.replace(primary_stress, '')
        modified = modified.replace(secondary_stress, '')
        log.append(log_msg) if before != modified else None
        
        # Appendix 9 transformations
        # 1) post-alveolar approximante
        # Replace /r/ with English post-alveolar approximant /ɹ̠/
        log_msg = "Replace /r/ with English post-alveolar approximant /ɹ̠/"
        before = modified
        modified = modified.replace('r', 'ɹ̠')
        log.append(log_msg) if before != modified else None
        
        # Replace [R] with English post-alveolar approximant /ɹ̠/
        log_msg = "Replace [R] with English post-alveolar approximant /ɹ̠/"
        before = modified
        modified = modified.replace('R', 'ɹ̠')
        log.append(log_msg) if before != modified else None

        # d → ̠ɾ / ɹ_V 
        log_msg = "d → ̠ɾ / ɹ_V"
        before = modified
        modified = re.sub(f'd(?=ɹ̠[{vowels}])', 'ɾ', modified)
        log.append(log_msg) if before != modified else None

        # Before [f], e.g., comfort [ˈkʌɱfət, ˈkʌɱfəɹ̠t] (e.g mf -> ɱf)
        log_msg = "mf -> ɱf"
        before = modified
        modified = modified.replace('mf', 'ɱf')
        log.append(log_msg) if before != modified else None

        # American English /l/ is always dark/velarized [ɫ]
        log_msg = "American English /l/ is always dark/velarized [ɫ]"
        before = modified
        modified = modified.replace('l', 'ɫ')
        log.append(log_msg) if before != modified else None

        # ə -> æ /#_ks
        if modified.startswith('əks'):
            modified = 'æk' + modified[2:]
            log.append("ə -> æ /#_ks")

        # ə -> ɪ / #ɹ̠_
        if modified.startswith('ɹ̠ə'):
            modified = re.sub(r"ɹ̠ə", "ɹ̠ɪ", modified, count=1)
            log.append("ə -> ɪ / #ɹ̠_")

        # əʊ -> oʊ
        before = modified
        modified = modified.replace('əʊ', 'oʊ')
        log.append("əʊ -> oʊ") if before != modified else None

        #əks -> #æks
        before = modified
        if modified.startswith("əks"):
            modified = modified.replace("əks", "æks", 1)
            log.append("əks -> æks (word-initial)")

        # eɹ̠ɪ -> ɛɹ̠ɪ
        before = modified
        modified = modified.replace('eɹ̠ɪ', 'ɛɹ̠ɪ')
        log.append("eɹ̠ɪ -> ɛɹ̠ɪ") if before != modified else None

        # [!ɛ]eɹ̠ -> ɛəɹ̠
        before = modified
        modified = modified.replace('eɹ̠', 'ɛəɹ̠')
        log.append("eɹ̠ -> ɛəɹ̠") if before != modified else None

        # additional step to make sure no doubled
        before = modified
        modified = modified.replace('ɛɛ', 'ɛ')
        log.append("ɛɛ -> ɛ (deduplicate)") if before != modified else None

        # Specific rule (not common)
        # snt -> sənt
        before = modified
        modified = modified.replace('snt', 'sənt')
        log.append("snt -> sənt") if before != modified else None

        # pɪɹ̠ -> pɪəɹ̠
        before = modified
        modified = modified.replace('pɪɹ̠', 'pɪəɹ̠')
        log.append("pɪɹ̠ -> pɪəɹ̠") if before != modified else None

        # ɔ -> a / _C
        before = modified
        modified = re.sub(f"ɔ(?=[{consonants}])", "a", modified)
        log.append("ɔ -> a / _C") if before != modified else None

        # jəɫ -> jʊɫ 
        before = modified
        modified = modified.replace("jəɫ", "jʊɫ")
        log.append("jəɫ -> jʊɫ") if before != modified else None

        # ʃn -> ʃən
        before = modified
        modified = modified.replace("ʃn", "ʃən")
        log.append("ʃn -> ʃən") if before != modified else None

        # ∅ → /j/ / [t, d, n, s, l] _ u
        before = modified
        for c in "tdnl":
            modified = modified.replace(f"{c}u", f"{c}ju")
        log.append("∅ → /j/ / [t,d,n,s,l] _ u") if before != modified else None

        #  t -> Ø / ʃ_n e.g (tʃən -> tʃn)
        before = modified
        modified = re.sub(r"t(ʃ.n)", r"\1", modified)
        log.append("t -> Ø / ʃ_n") if before != modified else None

        # aɹ̠-> ɔɹ̠
        before = modified
        modified = modified.replace("aɹ̠", "ɔɹ̠")
        log.append("aɹ̠ -> ɔɹ̠") if before != modified else None

        # aɫ -> ɑɫ
        before = modified
        modified = modified.replace("aɫ", "ɑɫ")
        log.append("aɫ -> ɑɫ") if before != modified else None

        # tʃu -> tʃʊ
        before = modified
        modified = modified.replace("tʃu", "tʃʊ")
        log.append("tʃu -> tʃʊ") if before != modified else None

        # ɹ̠əh -> ɹ̠oʊh
        before = modified
        modified = modified.replace("ɹ̠əh", "ɹ̠oʊh")
        log.append("ɹ̠əh -> ɹ̠oʊh") if before != modified else None

        # ɹ̠əkɫ -> ɹ̠oʊkɫ
        before = modified
        modified = modified.replace("ɹ̠əkɫ", "ɹ̠oʊkɫ")
        log.append("ɹ̠əkɫ -> ɹ̠oʊkɫ") if before != modified else None

        # bɫ# -> bəɫ# (end of word)
        before = modified
        if modified.endswith("bɫ"):
            modified = modified[:-2] + "bəɫ"
            log.append("bɫ# -> bəɫ# (word-final)")

        # ɛɹ̠# -> ɛəɹ̠# (end of word)
        before = modified
        if modified.endswith("ɛɹ̠"):
            modified = modified[:-3] + "ɛəɹ̠"
            log.append("ɛɹ̠# -> ɛəɹ̠# (word-final)")

        # ɛɫɪ -> ɛɫə
        before = modified
        modified = modified.replace("ɛɫɪ", "ɛɫə")
        log.append("ɛɫɪ -> ɛɫə") if before != modified else None

        # ɫad -> ɫɑd
        before = modified
        modified = modified.replace("ɫad", "ɫɑd")
        log.append("ɫad -> ɫɑd") if before != modified else None

        # as# -> ɑs# (end of word)
        before = modified
        if modified.endswith("as"):
            modified = modified[:-2] + "ɑs"
            log.append("as# -> ɑs# (word-final)")

        # kɫ# -> kəɫ# (end of word)
        before = modified
        if modified.endswith("kɫ"):
            modified = modified[:-2] + "kəɫ"
            log.append("kɫ# -> kəɫ# (word-final)")

        # #dɛz -> #dɪz (start of word)   
        before = modified
        if modified.startswith("dɛz"):
            modified = "dɪz" + modified[3:]
            log.append("#dɛz -> #dɪz (word-initial)")

        # əst -> ʌst
        before = modified
        modified = modified.replace("əst", "ʌst")
        log.append("əst -> ʌst") if before != modified else None

        # znt# -> zɛnt# (end of word)
        before = modified
        if modified.endswith("znt"):
            modified = modified[:-3] + "zɛnt"
            log.append("znt# -> zɛnt# (word-final)")

        # # ɛdɪ -> ɛɾɪ
        # before = modified
        # modified = modified.replace("ɛdɪ", "ɛɾɪ")
        # log.append("ɛdɪ -> ɛɾɪ") if before != modified else None

        # # ɑdɪ -> ɑɾɪ
        # before = modified
        # modified = modified.replace("ɑdɪ", "ɑɾɪ")
        # log.append("ɑdɪ -> ɑɾɪ") if before != modified else None

        # juɫ -> jʊɫ
        before = modified
        modified = modified.replace("juɫ", "jʊɫ")
        log.append("juɫ -> jʊɫ") if before != modified else None

        # # ɪdə -> ɪɾə
        # before = modified
        # modified = modified.replace("ɪdə", "ɪɾə")
        # log.append("ɪdə -> ɪɾə") if before != modified else None

        # ɹ̠də -> ɹ̠ɾə
        before = modified
        modified = modified.replace("ɹ̠də", "ɹ̠ɾə")
        log.append("ɹ̠də -> ɹ̠ɾə") if before != modified else None

        # # ɪ -> ə / #_
        # log_msg = "ɪ -> ə / #_"
        # before = modified
        # if modified.startswith('ɪ'):
        #     modified = 'ə' + modified[1:]
        #     log.append(log_msg)

        # e -> ɛ / #_
        log_msg = "e -> ɛ / #_"
        before = modified
        if modified.startswith('e'):
            modified = 'ɛ' + modified[1:]
            log.append(log_msg)

        return modified, log

    def apply_es_transformations(ipa_text):
        """
        Apply Spanish phonological transformations for PHOR-in-One analysis

        Args:
            ipa_text (str): Original Spanish IPA transcription

        Returns:
            str: Modified IPA with Spanish phonological rules applied
        """
        if not ipa_text or ipa_text == None:
            return ipa_text
        
        log = []

        modified = HandleIPA.standardize_ipa(ipa_text)
        # es standardize
        # split on "-", accounting for when there is a
        modified = modified.split("-")[0]
        # remove ' marks
        modified = modified.replace("'", '')
        modified = modified.replace("ˈ", '')

        vowels = 'aeiouəɛæɪʌ216,4'
        additional_vowels = ['ju', 'jʊ']
        consonants = 'bdksptJnɫɹ̠wm_vʒʃzfɡŋðɾhθ'
        voiced_consonants = '[bdɡvzʒmnɲŋlrɾjw]'


        # Replace /ʎ/ with /ʝ/
        before = modified
        modified = modified.replace('ʎ', 'ʝ')
        modified = modified.replace('λ', 'ʝ')
        log.append("Swap [ʎ] and [λ] with /ʝ/") if before != modified else None

        # Replace /r/ with Spanish alveolar trill /r/
        before = modified
        modified = modified.replace('r', 'r')  # Keep as /r/ for Spanish
        log.append("Replace /r/ with Spanish alveolar trill /r/") if before != modified else None

        # Replace [R] with Spanish simple alveolar tap/flap /ɾ/
        before = modified
        modified = modified.replace('R', 'ɾ')
        log.append("Replace [R] with Spanish simple alveolar tap/flap /ɾ/") if before != modified else None

        # Nasal assimilation: /n/ → [ɱ] before [f]
        before = modified
        modified = modified.replace('nf', 'ɱf')
        log.append("Nasal assimilation (nf -> ɱf)") if before != modified else None

        # /d/ → [ð] in all positions except word beginnings, after [n] and [l]
        before = modified
        modified = re.sub(r'(?<!^)(?<![nl])d', 'ð', modified)
        log.append("/d/ → [ð] in all positions except word beginnings, after [n] and [l]") if before != modified else None

        # /b/ → [β] in all positions except word beginnings and after nasal sounds [m]
        before = modified
        modified = re.sub(r'(?<!^)(?<!m)b', 'β', modified)
        log.append("/b/ to [β] (except word-initial, after m") if before != modified else None

        # /ɡ/ → [γ] in all positions except word beginnings and after [n]
        before = modified
        modified = re.sub(r'(?<!^)(?<!n)ɡ', 'γ', modified)
        modified = re.sub(r'(?<!^)(?<!n)g', 'γ', modified)
        log.append("/ɡ/ or /g/ to [γ] (except word-initial, after n") if before != modified else None


        # /s/ → apical [z̺] before voiced consonants
        before = modified
        modified = re.sub(f's(?={voiced_consonants})', 'z̺', modified)
        log.append("/s/ to [z̺] before voiced consonants") if before != modified else None

        # Then apply remaining /s/ → [s̺] in all other positions to differentiate from EP laminal
        before = modified
        modified = modified.replace('s', 's̺')
        log.append("remaining /s/ to [s̺]") if before != modified else None

        # /n/ -> [ŋ] when before [k], [g], or [x]
        before = modified
        modified = modified.replace('nk', 'ŋk')
        modified = modified.replace('ng', 'ŋg')
        modified = modified.replace('nx', 'ŋx')
        log.append("/n/ -> [ŋ] when before [k], [g], or [x]") if before != modified else None

        # dental z rule (z̺ -> s̺/ _j)
        before = modified
        modified = modified.replace('z̺j', 's̺j')
        log.append("dental z rule (z̺ -> s̺/ _j)") if before != modified else None

        # interdental d rule /d/ -> [ð] when it has a vowel in front of it, and an l after it
        before = modified
        vowels = '[aeiouy]' # larger vowel list perhaps .......
        modified = re.sub(f'(?<=l)ð(?={vowels})', 'd', modified)
        log.append("interdental d rule /d/ -> [ð] when it has a vowel in front of it, and an l after it") if before != modified else None

        # dental z rule if at the start of the word
        if modified.startswith('z'):
            modified = 'z̺' + modified[1:]
            log.append("dental z rule if at the start of the word")

        # dental z when after a vowel
        before = modified
        modified = modified.replace('zm', 'z̺m')
        log.append("dental z when after a vowel") if before != modified else None

        # I-transformition rule
        before = modified
        modified = modified.replace('θion', 'θjon')
        log.append("θion -> θjon") if before != modified else None

        # z tranformation 
        before = modified
        modified = modified.replace('zm', 'z̺m')
        modified = modified.replace('zn', 'z̺n')
        log.append("zm -> z̺m & zn -> z̺n") if before != modified else None

        # n-beta rule
        before = modified
        modified = modified.replace('nβ', 'mb')
        log.append("nβ -> mb") if before != modified else None

        # z -> z̺ / _b, g, d, m, l, r, n,
        before = modified
        modified = re.sub(r"z([bgdmlrn])", r"z̺\1", modified)
        log.append("z -> z̺ / _b, g, d, m, l, r, n") if before != modified else None

        # u --> w / C_V
        before = modified
        modified = re.sub(rf'(?<=[{consonants}])u(?=[{vowels}])', 'w', modified)
        log.append("u --> w / C_V") if before != modified else None

        # ????
        before = modified
        if "ju" in modified or "jʊ" in modified:
            for add_vowel in additional_vowels:
                modified = re.sub(f'(?<={add_vowel})u', 'u', modified)
        log.append("ju-jʊ rule") if before != modified else None

        # - look for the d -> ð  rule for ES in Table 1   -- MISSED  use es rule for ame ?
        # - s -> s̺ per Table 1    --  MISSED ?  use es rule for ame ?

        return modified, log