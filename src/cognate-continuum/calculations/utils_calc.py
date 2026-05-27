"""
Docstring for backend.modules.calculations.utils_calc
"""

def matrix_builder(matrix, str1, str2):
        # MATRIX PRETTY PRINT (format numbers so they present as three-significant-like values)
        # - values >= 10 -> one decimal place (e.g. 10.0)
        # - values < 10  -> two decimal places (e.g. 2.00)

        header_cells = ["“”"] + list(str2)

        def fmt_num(v):
            # keep non-numeric cells as-is
            try:
                fv = float(v)
            except Exception:
                return str(v)
            # formatting rule: >=10 -> 1 decimal, <10 -> 2 decimals
            if abs(fv) >= 10:
                return f"{fv:.1f}"
            else:
                return f"{fv:.2f}"

        # format every matrix cell according to fmt_num
        formatted_rows = [[fmt_num(v) for v in row] for row in matrix]

        # number of columns (including the leading label column)
        num_cols = len(header_cells)

        # compute column widths from header and all formatted rows
        col_widths = []
        for c in range(num_cols):
            max_w = len(header_cells[c])
            for row in formatted_rows:
                if c < len(row):
                    max_w = max(max_w, len(row[c]))
            col_widths.append(max_w)

        # compute label column width (row labels: “” or chars from str1)
        label_cells = ["“”"] + list(str1)
        label_width = max(len(x) for x in label_cells)

        # print top header (leave space for the left label column)
        matrix_print = ""
        header_line = " " * (label_width + 3) + "  ".join(header_cells[c].rjust(col_widths[c]) for c in range(num_cols))
        matrix_print += header_line + "\n"

        # print each row with its label (initial row uses the marker)
        for idx, row in enumerate(formatted_rows):
            label = "“”" if idx == 0 else str1[idx - 1]
            row_str = "  ".join(row[c].rjust(col_widths[c]) for c in range(num_cols))
            matrix_print += f"{label.rjust(label_width)} : {row_str}\n"
        
        return matrix_print

def backtrack_operations(matrix, str1, str2, k=1):
    """
    Backtracks through the LD matrix to find all optimal paths and count operations.
    
    Returns:
    {"sub_count": int or list, "delete_count": int or list, "insert_count": int or list}
    """
    str1_len = len(str1)
    str2_len = len(str2)
    
    # Track all paths: each path is (i, j, sub_count, delete_count, insert_count)
    all_paths = [(str1_len, str2_len, 0, 0, 0)]
    completed_paths = []
    
    while all_paths:
        i, j, sub_cnt, del_cnt, ins_cnt = all_paths.pop()
        
        # Base case: reached the start
        if i == 0 and j == 0:
            completed_paths.append((sub_cnt, del_cnt, ins_cnt))
            continue
        
        # Get current cell value
        current_cost = matrix[i][j]
        
        # Track which moves lead to an optimal path
        next_moves = []
        
        # Characters match and we came from diagonal
        if i > 0 and j > 0 and str1[i-1] == str2[j-1]:
            if matrix[i-1][j-1] == current_cost:
                next_moves.append((i-1, j-1, sub_cnt, del_cnt, ins_cnt))
        
        # Try diagonal (substitution) - only if chars don't match
        if i > 0 and j > 0:
            if matrix[i-1][j-1] + k == current_cost and str1[i-1] != str2[j-1]:
                next_moves.append((i-1, j-1, sub_cnt+1, del_cnt, ins_cnt))
        
        # Try up (deletion from str1)
        if i > 0:
            if matrix[i-1][j] + k == current_cost:
                next_moves.append((i-1, j, sub_cnt, del_cnt+1, ins_cnt))
        
        # Try left (insertion into str1)
        if j > 0:
            if matrix[i][j-1] + k == current_cost:
                next_moves.append((i, j-1, sub_cnt, del_cnt, ins_cnt+1))
        
        # Add all next moves to queue
        for ni, nj, s, d, i_cnt in next_moves:
            all_paths.append((ni, nj, s, d, i_cnt))
    
    # De-duplicate identical operation-count paths while preserving order
    unique_paths = []
    seen = set()
    for path in completed_paths:
        if path not in seen:
            seen.add(path)
            unique_paths.append(path)

    # Single unique path -> plain ints
    if len(unique_paths) == 1:
        sub_cnt, del_cnt, ins_cnt = unique_paths[0]
        return {"sub_count": sub_cnt, "delete_count": del_cnt, "insert_count": ins_cnt}

    def collapse(values):
        unique_vals = []
        seen_vals = set()
        for value in values:
            if value not in seen_vals:
                seen_vals.add(value)
                unique_vals.append(value)
        return unique_vals[0] if len(unique_vals) == 1 else unique_vals

    # Multiple unique paths -> per-metric lists only when values differ
    sub_counts = [path[0] for path in unique_paths]
    del_counts = [path[1] for path in unique_paths]
    ins_counts = [path[2] for path in unique_paths]

    return {
        "sub_count": collapse(sub_counts),
        "delete_count": collapse(del_counts),
        "insert_count": collapse(ins_counts),
    }