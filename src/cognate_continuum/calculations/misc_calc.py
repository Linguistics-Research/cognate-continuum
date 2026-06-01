'''
backend.modules.calculations.misc_calc

misc / self-implemented cognate continuum calculations
russian focus - phonetic 
'''

from .utils_calc import matrix_builder, backtrack_operations
from ..transformations import RussianTransform as tr
import unicodedata
# from Levenshtein import distance

class PPS:
    def __init__(self):
        pass

class RussianPhonetic:
    def ame_rus_phon_prototype(ame_str, rus_str, debug=False):
        # Unicode norm
        str1 = unicodedata.normalize("NFC", ame_str)
        str2 = unicodedata.normalize("NFC", rus_str)
        rus_dy = unicodedata.normalize("NFC", "jə")

        str2 = str2.replace(rus_dy, "ɉ")
        str2 = tr.normalize_russian(str2)
        
        # Get the lengths of the input strings
        str1_len = len(str1)
        str2_len = len(str2)

        # Init two rows
        # row (0, 2, 4, 6, ...)
        prev_row = [i * 1 for i in range(str2_len + 1)]
        curr_row = [0] * (str2_len + 1)

        # store full matrix for debug/inspection
        matrix = [prev_row.copy()]

        for i in range(1, str1_len + 1):
            curr_row[0] = i

            for j in range(1, str2_len + 1):
                if str1[i - 1] == str2[j - 1]:
                    # Characters match, no operation needed
                    curr_row[j] = prev_row[j - 1]
                else:
                    # Choose the minimum cost operation
                    # insertion: (i, j-1) -> (i, j)
                    insert_cost = curr_row[j - 1] + 1
                    
                    # deletion: (i-1, j) -> (i, j)
                    delete_cost = prev_row[j] + 1

                    # substitution: (i-1, j-1) -> (i, j)
                    substitution_cost = prev_row[j - 1] + 1

                    # Get the minimum cost operation
                    min_cost_operation = min(insert_cost, delete_cost, substitution_cost)

                    curr_row[j] = min_cost_operation

            # append a copy of the completed row to the matrix
            # print the current row with the corresponding char from str1
            matrix.append(curr_row.copy())
            # print(f"{str1[i-1]}: {'  '.join(map(str, curr_row))}")

            # Update prev_row with curr_row
            prev_row = curr_row.copy()

        # get matrix, nicely formated
        matrix_print = matrix_builder(matrix, str1, tr.denormalize_russian(str2))

        # The final element in the last row contains the Levenshtein distance
        dist = curr_row[str2_len]
        if debug:
            print(matrix_print)
            print(f"LD [{str1}] and [{str2}] = {dist}")

        ld = curr_row[str2_len]

        max_len = str1_len if str1_len >= str2_len else str2_len
        nld = 1 - (ld / max_len)
        matrix_print_excel = matrix_print.replace("  ", "    ")
        return {"ld": ld, "matrix": matrix_print_excel, "nld": nld}
    
class MiscCalc:
    
    # def standard_ld(word1: str, word2: str, debug: bool = False):
    #     ld = distance(word1, word2)
    #     # Get the lengths of the input strings
    #     str1_len = len(word1)
    #     str2_len = len(word2)
    #     max_len = str1_len if str1_len >= str2_len else str2_len
    #     nld = 1 - (ld / max_len)
    #     if debug:
    #         print("ld", ld, "matrix", None, "nld", nld)
    #     return {"ld": ld, "matrix": None, "nld": nld}

    @staticmethod
    def standard_ld(str1, str2, debug=False):
        '''
        Returns dict:
        {"ld": ld, "matrix_list": matrix, "matrix": debug_matrix, "nld": norm_lev_distance, "lengths": (str1_len, str2_len), "max_len":  max length between two strings, sub_count, delete_count, insert_count}
        '''
        # Get the lengths of the input strings
        str1_len = len(str1)
        str2_len = len(str2)

        # cost constant (k)
        k = 1

        # Init two rows
        # row (0, 2, 4, 6, ...)
        prev_row = [i * k for i in range(str2_len + 1)]
        curr_row = [0] * (str2_len + 1)

        # store full matrix for debug/inspection
        matrix = [prev_row.copy()]

        for i in range(1, str1_len + 1):
            curr_row[0] = i * k

            for j in range(1, str2_len + 1):
                if str1[i - 1] == str2[j - 1]:
                    # Characters match, no operation needed
                    curr_row[j] = prev_row[j - 1]
                else:
                    # Choose the minimum cost operation
                    # insertion: (i, j-1) -> (i, j)
                    insert_cost = curr_row[j - 1] + k
                    
                    # deletion: (i-1, j) -> (i, j)
                    delete_cost = prev_row[j] + k

                    # substitution: (i-1, j-1) -> (i, j)
                    substitution_cost = prev_row[j - 1] + k

                    # Get the minimum cost operation
                    min_cost_operation = min(insert_cost, delete_cost, substitution_cost)

                    if debug:
                        print(f" costs (insert, delete, sub) {insert_cost, delete_cost, substitution_cost}")
                    
                    curr_row[j] = min_cost_operation

            # append a copy of the completed row to the matrix
            matrix.append(curr_row.copy())

            # Update prev_row with curr_row
            prev_row = curr_row.copy()

        # Backtrack through matrix to get accurate operation counts from optimal path(s)
        ops_result = backtrack_operations(matrix, str1, str2, k)
        
        # get matrix, nicely formated
        matrix_print = matrix_builder(matrix, str1, str2)

        # The final element in the last row contains the Levenshtein distance
        ld = curr_row[str2_len]
        if debug:
            print(matrix_print)
            print(f"LD [{str1}] and [{str2}] = {ld}")
            print(f"Operations: {ops_result}")

        max_len = str1_len if str1_len >= str2_len else str2_len
        nld = 1 - (ld / max_len)
        matrix_print_excel = matrix_print.replace("  ", "    ")

        return {"ld": ld, "matrix": matrix_print_excel, "matrix_list": matrix, "nld": round(nld, 3), "lengths": (str1_len, str2_len), "max_len": max_len,
                "sub_count": ops_result["sub_count"], "delete_count": ops_result["delete_count"], "insert_count": ops_result["insert_count"]}