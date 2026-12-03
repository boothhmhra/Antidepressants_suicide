###################################################
# This script imports codelists for this study 
#
# Author: Helen Booth
#   MHRA 2026

###################################################

from ehrql import codelist_from_csv

antidepressant_codelist = codelist_from_csv(
    "codelists/antidepressants.csv",
    column="snomedcode",
    drug = "drug"
)