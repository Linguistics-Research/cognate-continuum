"""
Test on pps syllable counting.
Can be uncommented out with a different Excel file, if a realiable one is found.
"""
from pathlib import Path

import pytest

pd = pytest.importorskip("pandas")
pytest.importorskip("openpyxl")

from cognate_continuum import PPSTransform

DATA_FILE = Path(__file__).parent / "test_files" / "Word_pronunciation_data.xlsx"
SHEET_NAME = "Words - All"


# @pytest.mark.parametrize("required_col", ["Word", "# Syllables", "IPA"])
# def test_excel_has_expected_columns(required_col):
#     df = pd.read_excel(DATA_FILE, sheet_name=SHEET_NAME, header=1)
#     assert required_col in df.columns


# def test_syllable_count_matches_excel_reference_data():
#     """
#     Validate _syllable_count against the English pronunciation spreadsheet.

#     Sheet rules from project notes:
#     - Use sheet "Words - All"
#     - Skip first row; second row is header (header=1)
#     - Use columns: Word, # Syllables, IPA
#     """
#     df = pd.read_excel(DATA_FILE, sheet_name=SHEET_NAME, header=1)

#     mismatches = []

#     for _, row in df.iterrows():
#         ipa = row.get("IPA")
#         expected = row.get("# Syllables")
#         word = row.get("Word")

#         if pd.isna(ipa) or pd.isna(expected):
#             continue

#         ipa_text = str(ipa).strip()
#         if not ipa_text:
#             continue

#         try:
#             expected_count = int(expected)
#         except (TypeError, ValueError):
#             continue

#         got = PPSTransform._syllable_count(ipa_text)
#         if got != expected_count:
#             mismatches.append(
#                 {
#                     "word": str(word),
#                     "ipa": ipa_text,
#                     "expected": expected_count,
#                     "got": got,
#                 }
#             )

#     if mismatches:
#         preview = mismatches[0:100]
#         formatted = "\n".join(
#             f"- {m['word']}: IPA={m['ipa']} expected={m['expected']} got={m['got']}"
#             for m in preview
#         )
#         pytest.fail(
#             f"Found {len(mismatches)} syllable-count mismatches out of {len(df)} rows.\n"
#             f"First {len(preview)} mismatches:\n{formatted}"
#         )
