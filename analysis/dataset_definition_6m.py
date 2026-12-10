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

from ehrql import create_dataset, years, months
from ehrql.tables.tpp import (
    patients, 
    practice_registrations, 
    ons_deaths, 
    medications
)

# Taken from https://docs.opensafely.org/ehrql/how-to/codelists/
from codelists import antidepressant_codelist, suicide_codelist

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

# Index drug variable
dataset.index_drug = dataset.first_antidepressant_prescription_date.dmd_code.to_category(
    antidepressant_codelist
)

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

# check death date is after index date or null, and add date to dataset
dataset.death_date = ons_deaths.date

alive_at_index = (
    (dataset.death_date.is_null()) 
    | (dataset.death_date > dataset.first_antidepressant_prescription_date)
)

# Add numerator variable for suicide deaths
dataset.suicide_death = ons_deaths.where(
    ons_deaths.underlying_cause_of_death.is_in(suicide_codelist)
).where(
    dataset.death_date.is_after(dataset.first_antidepressant_prescription_date) & 
    dataset.death_date.is_on_or_before(dataset.first_antidepressant_prescription_date + months(6)
    )
.exists_for_patient()
)

inclusion_criteria = aged_12_or_over & was_registered_for_12m_at_index & alive_at_index

# function to create a dataset 
dataset.define_population(inclusion_criteria)
    
# add patient sex to the dataset
dataset.sex = patients.sex

# Add most recent antidepressant prescription date and type for each patient within the risk period
dataset.last_antidepressant_prescription_date = medications.where(
        medications.dmd_code.is_in(antidepressant_codelist)
).where(
        medications.date.is_after(dataset.first_antidepressant_prescription_date) 
        & medications.date.is_on_or_before(dataset.first_antidepressant_prescription_date + months(6))
).sort_by(
        medications.date
).last_for_patient().date

# Last drug variable
dataset.last_drug = dataset.last_antidepressant_prescription_date.dmd_code.to_category(
    antidepressant_codelist
)

# Classify patients at the end of the risk period
# Exposed
# dataset.exposed = 