"""
backend.modules.transformations.disc_star

disc* convert and revert tables
"""

class DiscStar:
    def convert(phonetic_ipa):
        """
        Apply DISC phonological transformations for PHOR-in-One analysis
        """
        # consonants transformations
        disc_modified = phonetic_ipa.replace('dʒ', '_')
        disc_modified = disc_modified.replace('tʃ', 'J')

        # Vowel transformations
        '''
        aɪ = 2
        eɪ = 1
        aʊ = 6
        ju !!! no disc
        jʊ !!! no disc
        oʊ = ,
        ɔɪ = 4
        '''
        disc_modified = disc_modified.replace('aɪ', '2')
        disc_modified = disc_modified.replace('eɪ', '1')
        disc_modified = disc_modified.replace('aʊ', '6')
        disc_modified = disc_modified.replace('oʊ', ',')
        disc_modified = disc_modified.replace('ɔɪ', '4')
        # made up ones (not in disc)
        disc_modified = disc_modified.replace('ju', '%')
        disc_modified = disc_modified.replace('jʊ', '~')
        disc_modified = disc_modified.replace('əʊ', '=')

        return disc_modified

        
    def revert(phonetic_ipa):
        """
        Revert DISC phonological transformations for PHOR-in-One analysis
        """
        # consonants transformations revert
        disc_modified = phonetic_ipa.replace('_', 'dʒ')
        disc_modified = disc_modified.replace('J', 'tʃ')

        # Vowel transformations revert
        # no disc for ju and jʊ
        disc_modified = disc_modified.replace('2', 'aɪ')
        disc_modified = disc_modified.replace('1', 'eɪ')
        disc_modified = disc_modified.replace('6', 'aʊ')
        
        disc_modified = disc_modified.replace(',', 'oʊ')
        disc_modified = disc_modified.replace('4', 'ɔɪ')

        # made up ones (not in disc)
        disc_modified = disc_modified.replace('=', 'əʊ')
        disc_modified = disc_modified.replace('%', 'ju')
        disc_modified = disc_modified.replace('~', 'jʊ')

        return disc_modified
