"""
backend.modules.transformations.handle_ipa
"""
import re
from .misc_transform import RussianTransform

class HandleIPA:
    def standardize_ipa(ipa_text):
        """
        Standardize IPA text for analysis
        Args:
            ipa_text (str): IPA transcription with potential brackets/slashes
        Returns:
            str: Cleaned IPA transcription
        """
        
        cleaned = ipa_text.strip()
        
        # Remove brackets and slashes 
        cleaned = cleaned.replace("[", "")
        cleaned = cleaned.replace("]", "")
        if cleaned.startswith('/') and cleaned.endswith('/'):
            cleaned = cleaned[1:-1]

        # Free Dictronary fixes
        # 1. Convert ASCII g (U+0067) to IPA script g; (U+0261))
        cleaned = cleaned.replace('g', 'ɡ')
        cleaned = cleaned.replace('∫', 'ʃ') #  at∫a (wrong) to atʃa 
        
        # 2. Convert single-character affricates  ʧ (U+02A7) to two-character sequences → tʃ (two chars)
        cleaned = cleaned.replace('ʧ', 'tʃ') # example in phor
        cleaned = cleaned.replace('ʤ', 'dʒ')
        cleaned = cleaned.replace('ɜ˞', 'ɜɹ̠')
        cleaned = cleaned.replace('ɚ', 'ɜɹ̠')  

        # russian conversion
        cleaned = cleaned.translate(RussianTransform.CYRILLIC_TO_LATIN)  

        # OED fixes
        # Remove leading 'ˌ' (stress mark)
        if cleaned.startswith('ˌ'):
            cleaned = cleaned[1:]

        # Swap barred I
        cleaned = cleaned.replace('ᵻ', 'ɪ')

        print(f" Initial Standardization: {cleaned}")

        # Step 1a: Remove letters a-z, except t, inside parentheses, but keep the parentheses
        cleaned = re.sub(r"(?<=\()[a-su-zA-SU-Z]+(?=\))", "", cleaned)
        print(f"            Standization step - removing letters in parentheses: {ipa_text.strip()} -> {cleaned}")

        # Step 1b
        # Remove t if (t) -> Ø / n_s
        cleaned = re.sub(r"n\(t\)s", "ns", cleaned)    # Remove t if (t) -> Ø / ʃ_n
        cleaned = re.sub(r"ʃ\(t\)n", "ʃn", cleaned)
        print(f"            Standization step - removing (t) in n_s or ʃ_n: {ipa_text.strip()} -> {cleaned}")

        # Step 2: Remove parentheses afterward, keeping characters that remain
        cleaned = re.sub(r"[()]", "", cleaned)
        print(f"            Standization step - handling parentheses: {ipa_text.strip()} -> {cleaned}")


        # Split on ", " and save first portion (for multi entries, gets only first)
        cleaned = cleaned.split(", ")[0]

        print(f"        Standardized IPA: {ipa_text.strip()} -> {cleaned}")

        return cleaned.strip()
    
    def pps_ipa_strip(ipa_text):
        """
        Minimal canonicalization for PPS feature extraction.

        This keeps stress marks and segment contrasts intact; it only removes
        outer delimiters and normalizes a few obvious transcription artifacts.
        """
        if ipa_text is None:
            return ""

        cleaned = ipa_text.strip()

        # Remove only external wrappers, not phonological markers like stress.
        if cleaned.startswith("[") and cleaned.endswith("]"):
            cleaned = cleaned[1:-1]
        if cleaned.startswith("/") and cleaned.endswith("/"):
            cleaned = cleaned[1:-1]

        cleaned = cleaned.strip()

        # Normalize a few transcription artifacts without collapsing contrastive detail.
        cleaned = cleaned.replace("g", "ɡ")
        cleaned = cleaned.replace("ʧ", "tʃ")
        cleaned = cleaned.replace("ʤ", "dʒ")
        cleaned = cleaned.replace("ᵻ", "ɪ")

        return cleaned.strip()