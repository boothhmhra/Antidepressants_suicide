###################################################
# This script defines a dataset of new antidepressants users 
# to explore the cumulative incidence of suicide in short
# time windows around treatment initiation.
#
# Author: Helen Booth
#   MHRA 2026

###################################################

# Dataset definition

###################################################

from ehrql import create_dataset, years
from ehrql.tables.tpp import (
    patients, 
    practice_registrations, 
    ons_deaths, 
    medications
)

# Taken from https://docs.opensafely.org/ehrql/how-to/codelists/
from codelists import antidepressant_codelist

###################################################

# Dataset definition

###################################################

# Study start and end dates
study_start = "2019-02-01"
study_end = "2025-12-31"

dataset = create_dataset()
dataset.configure_dummy_data(population_size=1000)

# First antidepressant prescription date for each patient within the study period
# Taken from https://docs.opensafely.org/ehrql/how-to/examples/#medications
dataset.first_antidepressant_prescription_date = medications.where(
        medications.dmd_code.is_in(antidepressant_codelist)
).where(
        medications.date.is_on_or_after(study_start) & medications.date.is_on_or_before(study_end)
).sort_by(
        medications.date
).first_for_patient().date

# Date of birth & age
dataset.date_of_birth = patients.date_of_birth
dataset.age_at_index = patients.age_on(dataset.first_antidepressant_prescription_date)

# Aged 12 or over at first Rx
aged_12_or_over = dataset.age_at_index >= 12

# check patient was registered at index date and for 1 year prior to index date, and that they have >1 day of follow-up in the study period
was_registered_for_12m_at_index = (
    practice_registrations
    .where(
        practice_registrations.start_date.is_on_or_before(
            dataset.first_antidepressant_prescription_date - years(1)
        )
    )
    .where(
        practice_registrations.end_date.is_after(
            dataset.first_antidepressant_prescription_date
        )
        | practice_registrations.end_date.is_null()
    )
    .exists_for_patient()
)

# check death date is after index date or null

dataset.death_date = ons_deaths.date

alive_at_index = (
    (dataset.death_date.is_null()) 
    | (dataset.death_date > dataset.first_antidepressant_prescription_date)
)

inclusion_criteria = aged_12_or_over & was_registered_for_12m_at_index & alive_at_index

# function to create a dataset 
dataset.define_population(inclusion_criteria)
    
################################################################

# Add variables to the dataset

################################################################
# adds a variable to the dataset
dataset.sex = patients.sex





## Define index date
#   index_date = campaign_start,

#   population = patients.satisfying(
#     """
#     age >= 12 AND age < 110
#     AND NOT has_died
#     AND covid_test_positive
#     AND registered_treated 
#     AND NOT 
#         (remdesivir
#         OR
#         casirivimab
#         )
#     """,
    
#     registered_treated = patients.registered_as_of("date_treated"),  
#   )
# # ensure the registration period is continuous
# return practice_registrations.spanning(date, date).exists_for_patient()