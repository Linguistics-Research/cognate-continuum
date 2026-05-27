"""
backend.modules.transformations.misc_transform
"""

class RussianTransform:
    """
    Docstring for RussianTransform
    """
    CYRILLIC_TO_LATIN = str.maketrans({
        'а': 'a',
        'е': 'e',
        'к': 'k',
        'м': 'm',
        'о': 'o',
        'т': 't',
    })

    LATIN_TO_CYRILLIC = str.maketrans({
        'a': 'а',
        'e': 'е',
        'k': 'к',
        'm': 'м',
        'o': 'о',
        't': 'т',
    })

    def normalize_russian(text: str) -> str:
        text = text.translate(RussianTransform.CYRILLIC_TO_LATIN)
        return text

    def denormalize_russian(text: str) -> str:
        text = text.translate(RussianTransform.LATIN_TO_CYRILLIC)
        return text

    def normalize_russian_phonetic(text: str) -> str: #?
        #  h-x; l-л; g-г; y-и
        text = text.translate(RussianTransform.CYRILLIC_TO_LATIN)
        text = text.replace("x", "h")
        text = text.replace("л", "l")
        text = text.replace("r", "g")
        text = text.replace("и", "y")
        return text