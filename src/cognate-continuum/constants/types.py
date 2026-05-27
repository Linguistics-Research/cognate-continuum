"""
backend.modules.constants.dataclasses
DataClasses for type references
"""
from typing import Tuple
from dataclasses import dataclass

@dataclass(frozen=True)
class LevenshteinResult:
    ld: float
    matrix_str: str
    matrix_list: list
    nld: float
    lengths: Tuple[int, int]
    max_len: int

@dataclass(frozen=True)
class WeberComponents:
    f_adjacent_pairs: int
    v_letter_pairs: int
    c_shared_letters: int
    a_average_length: float
    t_proportion: float
    b_first_letter: int
    e_last_letter: int

# @dataclass(frozen=True)
# class WeberOrdenDetails:
#     'shared_letters': shared_letters,
#     'shared_bigrams': shared_pairs,
#     'word1_bigrams': ordered_pairs_1,
#     'word2_bigrams': ordered_pairs_2,

@dataclass(frozen=True)
class WeberOrdenFullResult:
    gs: float
    os: float
    gs_self_score: float
    weber_components: WeberComponents