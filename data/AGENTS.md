# data/ — advisory controls

`claim_ledger.yaml` is a validation input (declarative), not an executable.
It registers sourced numeric claims for the ZORIN package so evidence
validation can check that reported metrics trace back to documented inputs.

The full [experiment plan](experiment_plan.yaml) and [domain profile](domain_profile.yaml)
preserve the model inputs, measurements and validation rules. Keep the root
Template files aligned with these declarations when changing a fixture or a figure.
The software coverage gate evaluates the package independently of model outcomes.
