# Medication Adherence Synthetic Dataset Report

**Synthetic data for an educational research prototype. Not clinically validated.**

Seed 42 | 5,000 rows | 29 columns (features, ID, target)

## Target distribution

| non_adherent | count | percent |
|---|---|---|
| 0 | 3298 | 66.0% |
| 1 | 1702 | 34.0% |

## Missing values (MCAR)

| column | count | percent |
|---|---|---|
| education_level | 75 | 1.50% |
| monthly_income_category | 75 | 1.50% |
| distance_to_health_facility_km | 75 | 1.50% |
| social_support_level | 75 | 1.50% |
| health_literacy_level | 75 | 1.50% |
| medication_belief | 75 | 1.50% |
| healthcare_provider_trust | 75 | 1.50% |

## Numerical summary

| feature | mean | std | min | 25% | median | 75% | max |
|---|---|---|---|---|---|---|---|
| age | 45.1 | 15.9 | 19.0 | 33.0 | 42.0 | 54.0 | 90.0 |
| number_of_chronic_conditions | 1.5 | 0.7 | 1.0 | 1.0 | 1.0 | 2.0 | 4.0 |
| treatment_duration_months | 42.4 | 35.0 | 1.0 | 17.0 | 33.0 | 58.0 | 260.0 |
| number_of_medications | 2.5 | 1.4 | 1.0 | 1.0 | 2.0 | 3.0 | 9.0 |
| medication_frequency_per_day | 1.7 | 0.8 | 1.0 | 1.0 | 1.0 | 2.0 | 4.0 |
| distance_to_health_facility_km | 6.2 | 5.8 | 0.2 | 2.3 | 4.4 | 8.1 | 80.0 |
| missed_appointments_last_6_months | 0.5 | 0.8 | 0.0 | 0.0 | 0.0 | 1.0 | 8.0 |
| missed_doses_last_30_days | 1.8 | 2.8 | 0.0 | 0.0 | 1.0 | 2.0 | 40.0 |

## Categorical distributions and non-adherence rate

Rates are unadjusted and reflect the simulation rules plus sampling noise. Small groups are especially noisy.

### gender

| value | count | percent | non-adherent |
|---|---|---|---|
| female | 2815 | 56.3% | 34.2% |
| male | 2185 | 43.7% | 33.8% |

### employment_status

| value | count | percent | non-adherent |
|---|---|---|---|
| farming | 1201 | 24.0% | 37.4% |
| formal | 1043 | 20.9% | 29.4% |
| informal | 1427 | 28.5% | 32.9% |
| retired | 472 | 9.4% | 39.0% |
| student | 179 | 3.6% | 31.3% |
| unemployed | 678 | 13.6% | 34.8% |

### education_level

| value | count | percent | non-adherent |
|---|---|---|---|
| (missing) | 75 | 1.5% | 54.7% |
| none | 591 | 11.8% | 44.0% |
| primary | 2068 | 41.4% | 34.5% |
| secondary | 1527 | 30.5% | 32.6% |
| tertiary | 739 | 14.8% | 25.6% |

### marital_status

| value | count | percent | non-adherent |
|---|---|---|---|
| divorced_separated | 564 | 11.3% | 34.9% |
| married | 3172 | 63.4% | 33.1% |
| single | 695 | 13.9% | 35.4% |
| widowed | 569 | 11.4% | 36.7% |

### location_type

| value | count | percent | non-adherent |
|---|---|---|---|
| rural | 3025 | 60.5% | 37.1% |
| urban | 1975 | 39.5% | 29.4% |

### chronic_condition

| value | count | percent | non-adherent |
|---|---|---|---|
| asthma | 504 | 10.1% | 32.7% |
| chronic_kidney_disease | 141 | 2.8% | 36.9% |
| depression | 184 | 3.7% | 33.7% |
| diabetes_type2 | 726 | 14.5% | 33.3% |
| epilepsy | 278 | 5.6% | 30.2% |
| heart_disease | 241 | 4.8% | 33.2% |
| hiv | 1286 | 25.7% | 33.9% |
| hypertension | 1640 | 32.8% | 35.4% |

### experienced_side_effects

| value | count | percent | non-adherent |
|---|---|---|---|
| 0 | 3585 | 71.7% | 31.6% |
| 1 | 1415 | 28.3% | 40.1% |

### severity_of_side_effects

| value | count | percent | non-adherent |
|---|---|---|---|
| mild | 798 | 16.0% | 35.3% |
| moderate | 446 | 8.9% | 43.9% |
| none | 3585 | 71.7% | 31.6% |
| severe | 171 | 3.4% | 52.6% |

### monthly_income_category

| value | count | percent | non-adherent |
|---|---|---|---|
| (missing) | 75 | 1.5% | 32.0% |
| high | 392 | 7.8% | 26.0% |
| low | 1870 | 37.4% | 33.9% |
| middle | 1180 | 23.6% | 32.5% |
| very_low | 1483 | 29.7% | 37.7% |

### health_insurance

| value | count | percent | non-adherent |
|---|---|---|---|
| 0 | 4252 | 85.0% | 34.6% |
| 1 | 748 | 15.0% | 30.6% |

### transport_access

| value | count | percent | non-adherent |
|---|---|---|---|
| 0 | 1723 | 34.5% | 37.7% |
| 1 | 3277 | 65.5% | 32.1% |

### medication_cost_burden

| value | count | percent | non-adherent |
|---|---|---|---|
| high | 1200 | 24.0% | 38.5% |
| low | 1800 | 36.0% | 30.4% |
| medium | 2000 | 40.0% | 34.6% |

### medication_reminder_usage

| value | count | percent | non-adherent |
|---|---|---|---|
| 0 | 3393 | 67.9% | 36.3% |
| 1 | 1607 | 32.1% | 29.4% |

### social_support_level

| value | count | percent | non-adherent |
|---|---|---|---|
| (missing) | 75 | 1.5% | 32.0% |
| high | 1477 | 29.5% | 27.6% |
| low | 1184 | 23.7% | 41.4% |
| medium | 2264 | 45.3% | 34.5% |

### health_literacy_level

| value | count | percent | non-adherent |
|---|---|---|---|
| (missing) | 75 | 1.5% | 33.3% |
| high | 1133 | 22.7% | 28.8% |
| low | 1473 | 29.5% | 42.5% |
| medium | 2319 | 46.4% | 31.3% |

### medication_belief

| value | count | percent | non-adherent |
|---|---|---|---|
| (missing) | 75 | 1.5% | 32.0% |
| negative | 785 | 15.7% | 52.2% |
| neutral | 1526 | 30.5% | 36.3% |
| positive | 2614 | 52.3% | 27.3% |

### medication_availability

| value | count | percent | non-adherent |
|---|---|---|---|
| always | 3000 | 60.0% | 29.5% |
| rarely | 500 | 10.0% | 49.8% |
| sometimes | 1500 | 30.0% | 37.8% |

### healthcare_provider_trust

| value | count | percent | non-adherent |
|---|---|---|---|
| (missing) | 75 | 1.5% | 32.0% |
| high | 1923 | 38.5% | 28.9% |
| low | 833 | 16.7% | 43.9% |
| medium | 2169 | 43.4% | 34.9% |

### follow_up_frequency

| value | count | percent | non-adherent |
|---|---|---|---|
| monthly | 2926 | 58.5% | 34.1% |
| quarterly | 1878 | 37.6% | 32.9% |
| weekly | 196 | 3.9% | 43.9% |

## Leakage and signal check

| test | ROC AUC |
|---|---|
| Missed doses alone (all rows) | 0.618 |
| Missed appointments alone (all rows) | 0.602 |
| Logistic regression, all features (test) | 0.701 |
| Without missed doses (test) | 0.688 |
| Without missed doses and appointments (test) | 0.663 |

`missed_doses_last_30_days` is past adherence behaviour. It is legitimate only if it is
recorded **before** the outcome window, which this dataset assumes. If your real label is derived
from the same 30 days, it is leakage and must be removed. Report results with and without it.

## Generation assumptions

- Adults aged 18 to 90; about 57% female and 62% rural. These are chosen values, not census estimates.
- Education, employment, income, insurance, distance and transport are correlated.
- ART for HIV is assumed to lower cost burden. Conditions are otherwise highly simplified.
- An unobserved "habit" variable drives both past behaviour and the outcome, plus independent noise.
- Higher risk: missed doses and appointments, cost burden, side-effect severity, poor availability, low trust,
  negative beliefs, low literacy, low support, distance, more daily doses, younger age, new treatment.
- Lower risk: high support, reminders, positive beliefs, high trust, transport.
- The intercept is calibrated to about 35% prevalence, then labels are sampled randomly.

## Limitations and synthetic bias

- **Not evidence.** Every coefficient was chosen by hand. A model that "discovers" that cost or support
  matters is only recovering what the script put in.
- **Not representative.** Marginal distributions and correlations were not fitted to Ugandan or East African data.
- **Simplified causality.** Effects are mostly additive with no real interactions; reminders have a fixed benefit,
  although in reality people with poor adherence may be the ones who start using them.
- **Stereotype risk.** Links between rurality, income, education and risk are built in. A model could rank poorer
  or rural patients as higher risk purely by construction.
- **Omitted factors.** Stigma, alcohol use, pill burden by regimen, stock-out timing and traditional medicine are
  not explicit.
- **Clean measurement.** Real self-reported missed doses suffer recall and social-desirability bias.
- **Easy missingness.** Real data are rarely missing completely at random.
- **No time or site structure**, so it cannot test drift or generalisation between facilities.
- **Comorbidity detail.** Only the primary condition is named; secondary conditions are a count.
- **Before real use:** real ethically approved data, clinical review, external validation, calibration and
  subgroup fairness testing would all be needed.

## Validation

- PASS: Exactly 5,000 records
- PASS: Unique patient IDs
- PASS: Binary target, no missing
- PASS: Prevalence 30-40%
- PASS: No duplicate rows (ignoring ID)
- PASS: Numeric ranges valid
- PASS: Only documented categories
- PASS: Missing 1-2% in selected columns only
- PASS: Side-effect flag matches severity
- PASS: Medicines >= conditions
- PASS: Treatment fits age
- PASS: Missed appointments <= scheduled
- PASS: Missed doses <= scheduled
- PASS: Retirees 55+, students 30 or under
