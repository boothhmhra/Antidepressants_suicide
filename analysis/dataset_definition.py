###################################################
# This script defines a dataset of new antidepressants users 
# to explore the cumulative incidence of suicide in short
# time windows around treatment initiation.
#
# Author: Helen Booth
#   MHRA 2026

###################################################

from ehrql import create_dataset
from ehrql.tables.tpp import (
    patients, 
    practice_registrations, 
    ons_deaths, 
    medications
)

# this is a function to create a dataset - it should always be called dataset and it defines the patients and variables you want
dataset = create_dataset()

index_date = "2019-02-01"

has_registration = practice_registrations.for_patient_on(
    index_date
).exists_for_patient()

# this sits within the create dataset function and defines conditions the population must meet
dataset.define_population(has_registration)

# adds a variable to the dataset
dataset.sex = patients.sex

