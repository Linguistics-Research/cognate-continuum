from typing import Dict, List, Any
from collections import Counter

class WeberOrden:
    """
    Weber (1970) Graphic Similarity (GS)
    Van Orden (1987) orthographic similarity normalization (OS)
    """
    
    def get_ordered_pairs(word: str) -> List[str]:
        """
        Get all ordered pairs (bigrams) from a word.
        For word "cat" -> ["ca", "at"]
        """
        pairs = []
        for i in range(len(word) - 1):
            pairs.append(word[i:i+2])
        return pairs
    
    
    def get_shared_letters(word1: str, word2: str) -> List[str]:
        # preserve multiplicity: return list with multiplicities (min counts)
        c1 = Counter(word1)
        c2 = Counter(word2)
        inter = c1 & c2
        shared_letters = []
        for char, count in inter.items():
            shared_letters.extend([char] * count)
        return shared_letters

    
    def get_shared_pairs(word1: str, word2: str) -> List[str]:
        """
        Get ordered pairs (bigrams) that appear in both words,
        preverving multiples
        """
        p1 = WeberOrden.get_ordered_pairs(word1)
        p2 = WeberOrden.get_ordered_pairs(word2)
        c1 = Counter(p1)
        c2 = Counter(p2)
        inter = c1 & c2  
        # return expanded list (multiplicity represented)
        shared_pairs = []
        for pair, count in inter.items():
            shared_pairs.extend([pair] * count)
        return shared_pairs
    
    def calculate_f(word1: str, word2: str) -> int:
        """
        F: Number of pairs of adjacent letters in the same order in both words.
        This counts shared bigrams.
        """
        return len(WeberOrden.get_shared_pairs(word1, word2))
    
    def calculate_v(word1: str, word2: str) -> int:
        """
        V: Number of pairs of adjacent letters in reverse order shared by word pairs.
        From Van Orden (1987): WAS/SAW has V=2 (AS and SA are reverse of each other)
        """
        pairs1 = WeberOrden.get_ordered_pairs(word1.lower())
        pairs2 = WeberOrden.get_ordered_pairs(word2.lower())
        
        v_count = 0
        for pair1 in pairs1:
            reversed_pair1 = pair1[::-1]  # Reverse the pair
            if reversed_pair1 in pairs2:
                v_count += 1
        
        return v_count
    
    def calculate_c(word1: str, word2: str) -> int:
        """
        C: Number of single letters that appear in both words.
        """
        return len(WeberOrden.get_shared_letters(word1, word2))
    
    def calculate_a(word1: str, word2: str) -> float:
        """
        A: Average number of letters in the two words.
        From Van Orden (1987): A = average number of letters in the two words
        """
        return (len(word1) + len(word2)) / 2.0
    
    def calculate_t(word1: str, word2: str) -> float:
        """
        T: Ratio of number of letters in the shorter word to the number in the longer.
        From Van Orden (1987): EVERY/VERY has T = 4/5 = 0.8
        """
        len1, len2 = len(word1), len(word2)
        shorter_len = min(len1, len2)
        longer_len = max(len1, len2)
        return shorter_len / longer_len if longer_len > 0 else 0
    
    def calculate_b(word1: str, word2: str) -> float:
        """
        B: First letter similarity (1 if same, 0 if different).
        """
        if len(word1) > 0 and len(word2) > 0:
            return 1.0 if word1[0].lower() == word2[0].lower() else 0.0
        return 0.0
    
    def calculate_e(word1: str, word2: str) -> float:
        """
        E: Last letter similarity (1 if same, 0 if different).
        """
        if len(word1) > 0 and len(word2) > 0:
            return 1.0 if word1[-1].lower() == word2[-1].lower() else 0.0
        return 0.0
    
    def calculate_gs(word1: str, word2: str) -> float:
        """
        Calculate the Graphemic Similarity (GS) score.
        Formula: 10*((50*f + 30*v + 10*c)/a + 5*t + 27*b + 18*e)
        """
        f = WeberOrden.calculate_f(word1, word2)
        v = WeberOrden.calculate_v(word1, word2)
        c = WeberOrden.calculate_c(word1, word2)
        a = WeberOrden.calculate_a(word1, word2)
        t = WeberOrden.calculate_t(word1, word2)
        b = WeberOrden.calculate_b(word1, word2)
        e = WeberOrden.calculate_e(word1, word2)
        
        # Avoid division by zero
        if a == 0:
            return 0.0
        
        gs = 10 * (((50 * f + 30 * v + 10 * c) / a) + 5 * t + 27 * b + 18 * e)
        return gs
    
    def calculate_van_orden_similarity(word1: str, word2: str) -> float:
        """
        Calculate Van Orden's orthographic similarity.
        Formula: GS(word1, word2) / GS(word1, word1)
        """
        gs_between = WeberOrden.calculate_gs(word1, word2)
        gs_self = WeberOrden.calculate_gs(word1, word1)
        
        # Avoid division by zero
        if gs_self == 0:
            return 0.0
        
        return gs_between / gs_self
    
    def analyze(word1: str, word2: str) -> Dict[str, Any]:
        """
        Perform complete Van Orden analysis of two words.
        """
        # Calculate all components
        f = WeberOrden.calculate_f(word1, word2)
        v = WeberOrden.calculate_v(word1, word2)
        c = WeberOrden.calculate_c(word1, word2)
        a = WeberOrden.calculate_a(word1, word2)
        t = WeberOrden.calculate_t(word1, word2)
        b = WeberOrden.calculate_b(word1, word2)
        e = WeberOrden.calculate_e(word1, word2)
        
        gs = WeberOrden.calculate_gs(word1, word2)
        gs_self = WeberOrden.calculate_gs(word1, word1)
        van_orden_similarity = WeberOrden.calculate_van_orden_similarity(word1, word2)
        
        # Get detailed breakdown
        shared_letters = WeberOrden.get_shared_letters(word1, word2)
        shared_pairs = WeberOrden.get_shared_pairs(word1, word2)
        ordered_pairs_1 = WeberOrden.get_ordered_pairs(word1)
        ordered_pairs_2 = WeberOrden.get_ordered_pairs(word2)
        
        return {
            'van_orden_similarity': van_orden_similarity,
            'gs_score': gs,
            'gs_self_score': gs_self,
            'components': {
                'f_adjacent_pairs': f,
                'v_letter_pairs': v,
                'c_shared_letters': c,
                'a_max_length': a,
                't_proportion': t,
                'b_first_letter': b,
                'e_last_letter': e
            },
            'details': {
                'shared_letters': shared_letters,
                'shared_bigrams': shared_pairs,
                'word1_bigrams': ordered_pairs_1,
                'word2_bigrams': ordered_pairs_2,
                'first_letter_match': word1[0].lower() == word2[0].lower() if len(word1) > 0 and len(word2) > 0 else False,
                'last_letter_match': word1[-1].lower() == word2[-1].lower() if len(word1) > 0 and len(word2) > 0 else False
            }
        }