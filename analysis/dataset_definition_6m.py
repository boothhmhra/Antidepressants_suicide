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

from ehrql import create_dataset, years, months, days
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
# Read parameters from .yaml - to add in once code is complete
# Study start and end dates
# study_start = get_parameter("study_start")
# study_end = get_parameter("study_start")
# Remove once code is ready
study_start = "2019-02-01"
study_end = "2025-12-31"

dataset = create_dataset()
dataset.configure_dummy_data(population_size=100)

# First antidepressant prescription date for each patient within the study period
# Taken from https://docs.opensafely.org/ehrql/how-to/examples/#medications
# First antidepressant prescription within the study period
first_antidepressant = (
    medications
    .where(
        medications.dmd_code.is_in(antidepressant_codelist)
    )
    .where(
        medications.date.is_on_or_after(study_start) &
        medications.date.is_on_or_before(study_end)
    )
    .sort_by(medications.date)
    .first_for_patient()
)

# Date of first antidepressant prescription
dataset.index_date = first_antidepressant.date

# Drug prescribed on that date
dataset.index_drug = first_antidepressant.dmd_code.to_category(
    antidepressant_codelist
)

# Date of birth & age
dataset.date_of_birth = patients.date_of_birth
dataset.age_at_index = patients.age_on(dataset.index_date)

# Aged 12 or over at first Rx
aged_12_or_over = dataset.age_at_index >= 12

# check patient was registered at index date and for 1 year prior to index date, and that they have >1 day of follow-up in the study period
was_registered_for_12m_at_index = (
    practice_registrations
    .where(
        practice_registrations.start_date.is_on_or_before(
            dataset.index_date - years(1)
        )
    )
    .where(
        practice_registrations.end_date.is_after(
            dataset.index_date
        )
        | practice_registrations.end_date.is_null()
    )
    .exists_for_patient()
)

# check death date is after index date or null, and add date to dataset
dataset.death_date = ons_deaths.date

alive_at_index = (
    (dataset.death_date.is_null()) 
    | (dataset.death_date > dataset.index_date)
)

# Add numerator variable for suicide deaths
dataset.suicide_death = (
    ons_deaths.underlying_cause_of_death.is_in(suicide_codelist)
    & ons_deaths.date.is_after(dataset.index_date) 
    & ons_deaths.date.is_on_or_before(dataset.index_date + months(6))
)

inclusion_criteria = aged_12_or_over & was_registered_for_12m_at_index & alive_at_index

# function to create a dataset 
dataset.define_population(inclusion_criteria)
    
# add patient sex to the dataset
dataset.sex = patients.sex

# Add most recent antidepressant prescription date and type for each patient within the risk period
last_antidepressant = (
    medications
    .where(
        medications.dmd_code.is_in(antidepressant_codelist)
).where(
        medications.date.is_after(dataset.index_date) 
        & medications.date.is_on_or_before(dataset.index_date + months(6))
).sort_by(
        medications.date
).last_for_patient()
)

# Last drug variable
dataset.last_drug = last_antidepressant.dmd_code.to_category(
    antidepressant_codelist
)

# Classify patients' treatment status at the end of the risk period
# Discontinued
dataset.discontinued = ~(
    medications.where(
       medications.dmd_code.is_in(antidepressant_codelist) &
       medications.date.is_on_or_between(dataset.index_date + months(6) - days(60), 
                                         dataset.index_date + months(6)) 
    ).exists_for_patient() 
) # Need to amend for fluoxetine...
# Exposed
dataset.exposed = (
    medications.where(
       medications.dmd_code.is_in(antidepressant_codelist) &
       medications.date.is_on_or_between(dataset.index_date + months(6) - days(60), 
                                         dataset.index_date + months(6))
    ).exists_for_patient()
    & (dataset.index_drug == dataset.last_drug)
)
# Switched
dataset.switched = (
    medications.where(
       medications.dmd_code.is_in(antidepressant_codelist) &
       medications.date.is_on_or_between(dataset.index_date + months(6) - days(60), 
                                         dataset.index_date + months(6))
    ).exists_for_patient()
    & (dataset.index_drug != dataset.last_drug)
)

# Censored
registration_ended = (
    practice_registrations
    .where(
        practice_registrations.end_date.is_on_or_between(
            dataset.index_date,
            dataset.index_date + months(6)
        )
    )
    .exists_for_patient()
)

non_suicide_death = (
    ons_deaths.date.is_on_or_between(
        dataset.index_date,
        dataset.index_date + months(6)
        )
    & (dataset.suicide_death == False)
)

dataset.censored = registration_ended | non_suicide_death

# Classify suicide events, creating numerator

         

   
