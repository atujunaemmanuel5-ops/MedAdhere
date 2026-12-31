"""Synthetic medication adherence dataset (educational use only; not clinical evidence).

Usage:  python generation_script.py
Needs:  numpy, pandas
Writes: medication_adherence_synthetic.csv, data_dictionary.csv, dataset_report.md
"""
from pathlib import Path
import numpy as np
import pandas as pd

SEED, N, TARGET_PREVALENCE, MISSING_RATE = 42, 5000, 0.35, 0.015
OUT = Path(__file__).resolve().parent
rng = np.random.default_rng(SEED)

CONDITIONS = ["hypertension", "hiv", "diabetes_type2", "asthma", "heart_disease",
              "epilepsy", "depression", "chronic_kidney_disease"]
MISSING_COLS = ["education_level", "monthly_income_category", "distance_to_health_facility_km",
                "social_support_level", "health_literacy_level", "medication_belief",
                "healthcare_provider_trust"]
LMH = ["low", "medium", "high"]


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def ordinal(score, labels, shares):
    """Cut a continuous score into ordered labels with the given marginal shares."""
    cuts = np.quantile(score, np.cumsum(shares)[:-1])
    return np.array(labels)[np.searchsorted(cuts, score)]


def choose(labels, probs):
    """One categorical draw per row from an (n, k) matrix of weights."""
    p = probs / probs.sum(axis=1, keepdims=True)
    idx = (rng.random((len(p), 1)) > p.cumsum(axis=1)).sum(axis=1)
    return np.array(labels)[np.minimum(idx, len(labels) - 1)]


def generate_features():
    n = N
    age = np.clip(np.round(18 + rng.gamma(2.6, 10.5, n)), 18, 90).astype(int)
    gender = rng.choice(["female", "male"], n, p=[0.57, 0.43])
    location = rng.choice(["rural", "urban"], n, p=[0.62, 0.38])
    urban = (location == "urban").astype(float)

    edu_score = 0.9 * urban - 0.025 * (age - 40) + rng.normal(0, 1, n)
    education = ordinal(edu_score, ["none", "primary", "secondary", "tertiary"],
                        [0.12, 0.42, 0.31, 0.15])
    edu_n = pd.Series(education).map({"none": 0, "primary": 1, "secondary": 2, "tertiary": 3}).to_numpy()

    w = np.zeros((n, 6))
    w[:, 0] = 0.08 + 0.10 * edu_n + 0.08 * urban                      # formal
    w[:, 1] = 0.34                                                    # informal / self-employed
    w[:, 2] = 0.10 + 0.32 * (1 - urban)                               # subsistence farming
    w[:, 3] = 0.17                                                    # unemployed
    w[:, 4] = np.where((age <= 30) & (edu_n >= 2), 0.45, 0.0)         # student
    w[:, 5] = np.where(age >= 60, 0.9, np.where(age >= 55, 0.2, 0.0)) # retired
    employment = choose(["formal", "informal", "farming", "unemployed", "student", "retired"], w)

    w = np.zeros((n, 4))
    w[:, 0] = np.clip((36 - age) / 18, 0.05, 1)    # single
    w[:, 1] = np.where(age < 22, 0.12, 0.62)       # married
    w[:, 2] = np.where(age < 24, 0.01, 0.12)       # divorced/separated
    w[:, 3] = np.clip((age - 35) / 100, 0.002, 1)  # widowed
    marital = choose(["single", "married", "divorced_separated", "widowed"], w)

    emp_effect = pd.Series(employment).map(
        {"formal": 1.4, "informal": 0.1, "farming": -0.4, "unemployed": -1.1,
         "student": -0.7, "retired": -0.2}).to_numpy()
    income_score = emp_effect + 0.35 * edu_n + 0.4 * urban + rng.normal(0, 0.9, n)
    income = ordinal(income_score, ["very_low", "low", "middle", "high"], [0.30, 0.38, 0.24, 0.08])
    inc_n = pd.Series(income).map({"very_low": 0, "low": 1, "middle": 2, "high": 3}).to_numpy()

    insurance = rng.binomial(1, sigmoid(-3.0 + 1.5 * (employment == "formal") + 0.55 * inc_n))
    distance = np.round(np.clip(rng.lognormal(np.where(urban == 1, 0.8, 1.9), 0.7), 0.1, 80), 1)
    transport = rng.binomial(1, sigmoid(0.3 + 0.55 * inc_n + 0.6 * urban - 0.06 * distance))

    age_c = (age - 45) / 15
    base = np.array([0.33, 0.24, 0.16, 0.10, 0.05, 0.05, 0.04, 0.03])
    slope = np.array([0.7, -0.45, 0.45, -0.3, 0.5, -0.4, -0.15, 0.3])
    condition = choose(CONDITIONS, base * np.exp(np.outer(age_c, slope)))

    n_cond = 1 + np.minimum(rng.poisson(np.clip(0.2 + 0.018 * (age - 30), 0.08, 1.1)), 3)
    n_meds = np.minimum(n_cond + rng.poisson(0.5 + 0.35 * n_cond), 10)
    freq = choose(["1", "2", "3", "4"], np.column_stack(
        [np.full(n, 0.50), np.full(n, 0.33), 0.08 + 0.02 * n_meds, 0.01 + 0.008 * n_meds])).astype(int)
    # Treatment cannot begin before roughly age 8 in this simulation.
    duration = np.minimum(1 + rng.gamma(1.4, 30, n).astype(int), np.minimum((age - 8) * 12, 300))

    side = rng.binomial(1, sigmoid(-1.35 + 0.17 * n_meds))
    severity = np.where(side == 1, rng.choice(["mild", "moderate", "severe"], n, p=[0.58, 0.31, 0.11]), "none")

    free_programme = condition == "hiv"  # assumption: ART is mostly free at point of care
    burden_score = (0.3 * n_meds - 0.6 * inc_n - 0.9 * insurance - 1.3 * free_programme
                    + rng.normal(0, 0.9, n))
    burden = ordinal(burden_score, LMH, [0.36, 0.40, 0.24])

    literacy = ordinal(0.8 * edu_n + rng.normal(0, 1, n), LMH, [0.30, 0.47, 0.23])
    support = ordinal(0.4 * (marital == "married") + rng.normal(0, 1, n), LMH, [0.24, 0.46, 0.30])
    lit_n = pd.Series(literacy).map({"low": 0, "medium": 1, "high": 2}).to_numpy()
    trust = ordinal(rng.normal(0, 1, n), LMH, [0.17, 0.44, 0.39])
    belief = ordinal(0.45 * lit_n + 0.5 * (trust == "high") - 0.5 * (trust == "low")
                     - 0.35 * side + rng.normal(0, 1, n),
                     ["negative", "neutral", "positive"], [0.16, 0.31, 0.53])
    reminder = rng.binomial(1, sigmoid(-1.4 + 0.4 * edu_n + 0.3 * urban - 0.015 * (age - 40)))
    availability = ordinal(0.6 * urban - 0.015 * distance + rng.normal(0, 1, n),
                           ["rarely", "sometimes", "always"], [0.10, 0.30, 0.60])

    w = np.column_stack([np.where(duration <= 3, 0.30, 0.03),
                         np.full(n, 0.62),
                         np.where(duration > 12, 0.45, 0.20)])
    follow_up = choose(["weekly", "monthly", "quarterly"], w)

    return pd.DataFrame({
        "patient_id": [f"SYN{i:05d}" for i in range(1, n + 1)],
        "age": age, "gender": gender, "employment_status": employment,
        "education_level": education, "marital_status": marital, "location_type": location,
        "chronic_condition": condition, "number_of_chronic_conditions": n_cond,
        "treatment_duration_months": duration, "number_of_medications": n_meds,
        "medication_frequency_per_day": freq, "experienced_side_effects": side,
        "severity_of_side_effects": severity, "monthly_income_category": income,
        "health_insurance": insurance, "distance_to_health_facility_km": distance,
        "transport_access": transport, "medication_cost_burden": burden,
        "missed_appointments_last_6_months": 0, "missed_doses_last_30_days": 0,
        "medication_reminder_usage": reminder, "social_support_level": support,
        "health_literacy_level": literacy, "medication_belief": belief,
        "medication_availability": availability, "healthcare_provider_trust": trust,
        "follow_up_frequency": follow_up,
    })


def add_behaviour_and_target(df):
    """Target represents adherence in the period AFTER the features are recorded."""
    n = len(df)
    sev = df.severity_of_side_effects
    # Shared structural risk (linear predictor) from observed features.
    risk = (
        0.55 * (df.medication_cost_burden == "high") + 0.2 * (df.medication_cost_burden == "medium")
        + 0.75 * (sev == "severe") + 0.35 * (sev == "moderate") + 0.08 * (sev == "mild")
        + 0.85 * (df.medication_availability == "rarely") + 0.35 * (df.medication_availability == "sometimes")
        - 0.45 * (df.social_support_level == "high") + 0.3 * (df.social_support_level == "low")
        - 0.3 * df.medication_reminder_usage
        - 0.4 * (df.medication_belief == "positive") + 0.45 * (df.medication_belief == "negative")
        + 0.25 * (df.health_literacy_level == "low") - 0.15 * (df.health_literacy_level == "high")
        + 0.3 * (df.healthcare_provider_trust == "low") - 0.2 * (df.healthcare_provider_trust == "high")
        + 0.012 * np.minimum(df.distance_to_health_facility_km, 30) - 0.2 * df.transport_access
        + 0.18 * (df.medication_frequency_per_day - 1) + 0.05 * (df.number_of_medications - 3)
        + 0.3 * (df.age < 30) + 0.2 * (df.treatment_duration_months <= 6)
    ).to_numpy(dtype=float, copy=True)
    risk = risk - risk.mean()
    habit = rng.normal(0, 1, n)  # unobserved: forgetfulness, routine, stigma, etc.

    # Missed doses: noisy, over-dispersed counts, capped at doses scheduled in 30 days.
    mean_missed = np.exp(0.4 + 0.45 * risk + 0.55 * habit)
    doses = rng.poisson(rng.gamma(1.5, mean_missed / 1.5))
    df["missed_doses_last_30_days"] = np.minimum(doses, 30 * df.medication_frequency_per_day)

    # Missed appointments cannot exceed appointments scheduled in the observed window.
    per_month = df.follow_up_frequency.map({"weekly": 4, "monthly": 1, "quarterly": 1 / 3}).to_numpy()
    scheduled = np.floor(np.minimum(df.treatment_duration_months, 6) * per_month + 1e-9).astype(int)
    p_miss = sigmoid(-2.2 + 0.55 * risk + 0.45 * habit + rng.normal(0, 0.5, n))
    p_miss = np.where(df.follow_up_frequency == "weekly", p_miss * 0.5, p_miss)
    df["missed_appointments_last_6_months"] = rng.binomial(scheduled, p_miss)

    score = (risk + 0.55 * habit
             + 0.07 * np.minimum(df.missed_doses_last_30_days, 15)
             + 0.22 * np.minimum(df.missed_appointments_last_6_months, 5)
             + rng.normal(0, 0.6, n)).to_numpy()  # irreducible noise

    lo, hi = -15.0, 15.0
    for _ in range(60):  # bisection: set intercept to hit the target prevalence
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if sigmoid(score + mid).mean() < TARGET_PREVALENCE else (lo, mid)
    df["non_adherent"] = rng.binomial(1, sigmoid(score + mid))
    return df


def add_missing(df):
    """Missing completely at random, after the target is generated."""
    k = int(round(len(df) * MISSING_RATE))
    for col in MISSING_COLS:
        df.loc[rng.choice(len(df), k, replace=False), col] = np.nan
    return df


ALLOWED = {
    "gender": ["female", "male"],
    "employment_status": ["formal", "informal", "farming", "unemployed", "student", "retired"],
    "education_level": ["none", "primary", "secondary", "tertiary"],
    "marital_status": ["single", "married", "divorced_separated", "widowed"],
    "location_type": ["rural", "urban"], "chronic_condition": CONDITIONS,
    "experienced_side_effects": [0, 1],
    "severity_of_side_effects": ["none", "mild", "moderate", "severe"],
    "monthly_income_category": ["very_low", "low", "middle", "high"],
    "health_insurance": [0, 1], "transport_access": [0, 1], "medication_cost_burden": LMH,
    "medication_reminder_usage": [0, 1], "social_support_level": LMH, "health_literacy_level": LMH,
    "medication_belief": ["positive", "neutral", "negative"],
    "medication_availability": ["always", "sometimes", "rarely"],
    "healthcare_provider_trust": LMH, "follow_up_frequency": ["weekly", "monthly", "quarterly"],
    "non_adherent": [0, 1],
}
RANGES = {"age": (18, 90), "number_of_chronic_conditions": (1, 4),
          "treatment_duration_months": (1, 300), "number_of_medications": (1, 10),
          "medication_frequency_per_day": (1, 4), "distance_to_health_facility_km": (0.1, 80),
          "missed_appointments_last_6_months": (0, 24), "missed_doses_last_30_days": (0, 120)}
DESCRIPTIONS = {
    "patient_id": "Synthetic identifier (not a model feature)", "age": "Age in years",
    "gender": "Gender", "employment_status": "Main employment status",
    "education_level": "Highest education level", "marital_status": "Marital status",
    "location_type": "Residence type", "chronic_condition": "Primary chronic condition",
    "number_of_chronic_conditions": "Count including the primary condition",
    "treatment_duration_months": "Months on treatment", "number_of_medications": "Current medicines",
    "medication_frequency_per_day": "Daily dosing occasions",
    "experienced_side_effects": "1 = side effects experienced",
    "severity_of_side_effects": "Worst severity; 'none' if no side effects",
    "monthly_income_category": "Relative household income band (no currency thresholds)",
    "health_insurance": "1 = insured", "distance_to_health_facility_km": "Distance to facility, km",
    "transport_access": "1 = reliable transport", "medication_cost_burden": "Perceived cost burden",
    "missed_appointments_last_6_months": "Appointments missed before prediction time",
    "missed_doses_last_30_days": "Doses missed before prediction time (strong proxy; see report)",
    "medication_reminder_usage": "1 = uses reminders", "social_support_level": "Social support",
    "health_literacy_level": "Health literacy", "medication_belief": "Attitude to medicines",
    "medication_availability": "How often medicines are obtainable",
    "healthcare_provider_trust": "Trust in provider", "follow_up_frequency": "Scheduled follow-up",
    "non_adherent": "TARGET: 1 = non-adherent in the following period, 0 = adherent",
}


def validate(df):
    checks = {
        "Exactly 5,000 records": len(df) == 5000,
        "Unique patient IDs": df.patient_id.is_unique and df.patient_id.notna().all(),
        "Binary target, no missing": set(df.non_adherent) == {0, 1},
        "Prevalence 30-40%": 0.30 <= df.non_adherent.mean() <= 0.40,
        "No duplicate rows (ignoring ID)": not df.drop(columns="patient_id").duplicated().any(),
        "Numeric ranges valid": all(df[c].dropna().between(*r).all() for c, r in RANGES.items()),
        "Only documented categories": all(df[c].dropna().isin(v).all() for c, v in ALLOWED.items()),
        "Missing 1-2% in selected columns only": all(
            (0.01 <= df[c].isna().mean() <= 0.02) if c in MISSING_COLS else df[c].notna().all()
            for c in df),
        "Side-effect flag matches severity": ((df.experienced_side_effects == 0)
                                              == (df.severity_of_side_effects == "none")).all(),
        "Medicines >= conditions": (df.number_of_medications >= df.number_of_chronic_conditions).all(),
        "Treatment fits age": (df.treatment_duration_months <= (df.age - 8) * 12).all(),
        "Missed appointments <= scheduled": (df.missed_appointments_last_6_months <= np.floor(
            np.minimum(df.treatment_duration_months, 6)
            * df.follow_up_frequency.map({"weekly": 4, "monthly": 1, "quarterly": 1 / 3}) + 1e-9)).all(),
        "Missed doses <= scheduled": (df.missed_doses_last_30_days
                                      <= 30 * df.medication_frequency_per_day).all(),
        "Retirees 55+, students 30 or under": bool(
            (df.loc[df.employment_status == "retired", "age"] >= 55).all()
            and (df.loc[df.employment_status == "student", "age"] <= 30).all()),
    }
    failed = [k for k, ok in checks.items() if not ok]
    if failed:
        raise AssertionError(f"Validation failed: {failed}")
    return checks


def auc(y, s):
    r = pd.Series(s).rank().to_numpy()
    p = y.sum()
    return (r[y == 1].sum() - p * (p + 1) / 2) / (p * (len(y) - p))


def baseline_auc(df, drop=()):
    """Ridge logistic regression (NumPy), 75/25 split; a sanity check, not a tuned model."""
    X = df.drop(columns=["patient_id", "non_adherent", *drop])
    num = X.select_dtypes("number").columns
    cat = X.columns.difference(num)
    order = np.random.default_rng(0).permutation(len(df))
    tr, te = order[:3750], order[3750:]
    X = pd.concat([X[num], pd.get_dummies(X[cat], dummy_na=True)], axis=1).astype(float)
    X = X.fillna(X.iloc[tr].median())
    X = (X - X.iloc[tr].mean()) / X.iloc[tr].std().replace(0, 1)
    A = np.column_stack([np.ones(len(X)), X.fillna(0).to_numpy()])
    y = df.non_adherent.to_numpy()
    b, ridge = np.zeros(A.shape[1]), np.eye(A.shape[1])
    ridge[0, 0] = 0
    for _ in range(30):
        p = sigmoid(A[tr] @ b)
        H = (A[tr] * (p * (1 - p))[:, None]).T @ A[tr] + ridge
        b += np.linalg.solve(H, A[tr].T @ (y[tr] - p) - ridge @ b)
    return auc(y[te], A[te] @ b)


def md(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(str(v) for v in r) + " |" for r in rows]
    return "\n".join(lines)


def write_dictionary(df):
    rows = []
    for c in df:
        if c in ALLOWED:
            values = "; ".join(map(str, ALLOWED[c]))
        elif c in RANGES:
            values = f"{RANGES[c][0]} to {RANGES[c][1]}"
        else:
            values = "SYN00001 to SYN05000"
        dtype = ("string" if c == "patient_id" else "float" if c == "distance_to_health_facility_km"
                 else "integer" if c in RANGES else "binary integer" if ALLOWED[c] == [0, 1]
                 else "categorical")
        rows.append({"column_name": c, "description": DESCRIPTIONS[c], "data_type": dtype,
                     "possible_values": values, "may_be_missing": c in MISSING_COLS})
    pd.DataFrame(rows).to_csv(OUT / "data_dictionary.csv", index=False)


def write_report(df, checks):
    y = df.non_adherent.to_numpy()
    out = ["# Medication Adherence Synthetic Dataset Report",
           "**Synthetic data for an educational research prototype. Not clinically validated.**",
           f"Seed {SEED} | {len(df):,} rows | {df.shape[1]} columns (features, ID, target)",
           "## Target distribution",
           md(["non_adherent", "count", "percent"],
              [(k, v, f"{v / len(df):.1%}") for k, v in df.non_adherent.value_counts().sort_index().items()]),
           "## Missing values (MCAR)",
           md(["column", "count", "percent"],
              [(c, df[c].isna().sum(), f"{df[c].isna().mean():.2%}") for c in MISSING_COLS]),
           "## Numerical summary",
           md(["feature", "mean", "std", "min", "25%", "median", "75%", "max"],
              [(c, *[f"{df[c].describe()[k]:.1f}" for k in
                     ["mean", "std", "min", "25%", "50%", "75%", "max"]]) for c in RANGES]),
           "## Categorical distributions and non-adherence rate",
           "Rates are unadjusted and reflect the simulation rules plus sampling noise. "
           "Small groups are especially noisy."]
    for c in ALLOWED:
        if c == "non_adherent":
            continue
        g = df.groupby(df[c].astype(object).fillna("(missing)")).non_adherent.agg(["size", "mean"])
        out += [f"### {c}", md(["value", "count", "percent", "non-adherent"],
                [(i, int(r["size"]), f"{r['size'] / len(df):.1%}", f"{r['mean']:.1%}")
                 for i, r in g.iterrows()])]
    out += ["## Leakage and signal check",
            md(["test", "ROC AUC"], [
                ("Missed doses alone (all rows)", f"{auc(y, df.missed_doses_last_30_days):.3f}"),
                ("Missed appointments alone (all rows)", f"{auc(y, df.missed_appointments_last_6_months):.3f}"),
                ("Logistic regression, all features (test)", f"{baseline_auc(df):.3f}"),
                ("Without missed doses (test)", f"{baseline_auc(df, ['missed_doses_last_30_days']):.3f}"),
                ("Without missed doses and appointments (test)", f"{baseline_auc(df, ['missed_doses_last_30_days', 'missed_appointments_last_6_months']):.3f}")]),
            """`missed_doses_last_30_days` is past adherence behaviour. It is legitimate only if it is
recorded **before** the outcome window, which this dataset assumes. If your real label is derived
from the same 30 days, it is leakage and must be removed. Report results with and without it.""",
            "## Generation assumptions",
            """- Adults aged 18 to 90; about 57% female and 62% rural. These are chosen values, not census estimates.
- Education, employment, income, insurance, distance and transport are correlated.
- ART for HIV is assumed to lower cost burden. Conditions are otherwise highly simplified.
- An unobserved "habit" variable drives both past behaviour and the outcome, plus independent noise.
- Higher risk: missed doses and appointments, cost burden, side-effect severity, poor availability, low trust,
  negative beliefs, low literacy, low support, distance, more daily doses, younger age, new treatment.
- Lower risk: high support, reminders, positive beliefs, high trust, transport.
- The intercept is calibrated to about 35% prevalence, then labels are sampled randomly.""",
            "## Limitations and synthetic bias",
            """- **Not evidence.** Every coefficient was chosen by hand. A model that "discovers" that cost or support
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
  subgroup fairness testing would all be needed.""",
            "## Validation", "\n".join(f"- PASS: {k}" for k in checks)]
    (OUT / "dataset_report.md").write_text("\n\n".join(out) + "\n", encoding="utf-8")


def main():
    df = add_missing(add_behaviour_and_target(generate_features()))
    checks = validate(df)
    path = OUT / "medication_adherence_synthetic.csv"
    df.to_csv(path, index=False)
    # Re-validate the saved file. Only empty cells are missing; "none" is a real category.
    back = pd.read_csv(path, keep_default_na=False, na_values=[""])
    validate(back)
    write_dictionary(back)
    write_report(back, checks)
    print(f"Done. {len(back)} rows, prevalence {back.non_adherent.mean():.1%}; all checks passed.")


if __name__ == "__main__":
    main()
