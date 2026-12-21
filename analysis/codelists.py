###################################################
# This script imports codelists for this study 
#
# Author: Helen Booth
#   MHRA 2026

###################################################

from ehrql import codelist_from_csv

antidepressant_codelist = codelist_from_csv(
    "codelists/test_AD.csv",
    column="dmdcode",
    category_column="drug",
)

suicide_codelist = codelist_from_csv(
    "codelists/suicide_codelist.csv",
    column = "icdcode",
    category_column="concept"
)