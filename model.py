"""Exploratory weighted logistic-regression comparisons for BRFSS."""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


LIFESTYLE_CANDIDATES = [
    "SLEPTIM1", "_SLEPTIM1", "EXERANY2", "_TOTINDA", "_RFSMOK3",
    "_SMOKER3", "_BMI5CAT", "_FRUTSU1", "_VEGESU1",
    "SMOKE100", "SMOKDAY2", "ALCDAY4", "AVEDRNK4", "DRNK3GE5", "_RFDRHV9",
]
CIRCUMSTANCE_CANDIDATES = [
    "_INCOMG1", "INCOME3", "EDUCA", "EMPLOY1", "PRIMINS2", "_HLTHPL2",
    "MEDCOST1", "PERSDOC3", "CHECKUP1", "RENTHOM1", "_AGEG5YR", "SEXVAR", "MARITAL",
]


def available_feature_groups(data):
    columns = set(data.columns)
    lifestyle = [c for c in LIFESTYLE_CANDIDATES if c in columns]
    circumstance = [c for c in CIRCUMSTANCE_CANDIDATES if c in columns]
    return lifestyle, circumstance


def train_model_comparison(data, max_rows=60000, random_state=42):
    """Compare lifestyle-only, circumstance-only, and combined models.

    Outcome: GENHLTH 4 or 5 (fair/poor) versus 1-3.
    Uses _LLCPWT as sample weights during fitting. Metrics are evaluated on a
    held-out respondent sample and are not design-based survey inference.
    """
    if "GENHLTH" not in data or "_LLCPWT" not in data:
        raise KeyError("Dataset must contain GENHLTH and _LLCPWT.")
    lifestyle, circumstance = available_feature_groups(data)
    groups = {
        "Lifestyle only": lifestyle,
        "Circumstances / demographics only": circumstance,
        "Combined": list(dict.fromkeys(lifestyle + circumstance)),
    }
    if not lifestyle or not circumstance:
        missing = []
        if not lifestyle: missing.append("lifestyle")
        if not circumstance: missing.append("socioeconomic/demographic")
        raise ValueError(
            "Could not identify available variables for: " + ", ".join(missing) +
            ". Check the 2025 codebook variable names before interpreting model comparisons."
        )

    frame = data[["GENHLTH", "_LLCPWT"] + groups["Combined"]].copy()
    frame["GENHLTH"] = pd.to_numeric(frame["GENHLTH"], errors="coerce")
    frame["_LLCPWT"] = pd.to_numeric(frame["_LLCPWT"], errors="coerce")
    frame = frame.loc[frame["GENHLTH"].isin([1, 2, 3, 4, 5])]
    frame["target"] = frame["GENHLTH"].isin([4, 5]).astype(int)
    frame = frame.loc[frame["_LLCPWT"].notna() & (frame["_LLCPWT"] > 0)]
    if len(frame) > max_rows:
        frame = frame.sample(max_rows, random_state=random_state)

    y = frame["target"]
    weights = frame["_LLCPWT"]
    indices_train, indices_test = train_test_split(
        frame.index, test_size=0.25, random_state=random_state, stratify=y
    )
    rows, fitted = [], {}
    for name, features in groups.items():
        # BRFSS numeric codes generally represent categories, not continuous
        # measurements. Treat predictors as categorical to avoid imposing
        # artificial numeric distances between response codes.
        X = frame[features].astype("object")
        X = X.where(frame[features].notna(), np.nan)
        categorical_pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ])
        transformer = ColumnTransformer([
            ("categorical", categorical_pipe, features),
        ])
        pipeline = Pipeline([
            ("prep", transformer),
            ("model", LogisticRegression(max_iter=700, class_weight="balanced")),
        ])
        pipeline.fit(X.loc[indices_train], y.loc[indices_train],
                     model__sample_weight=weights.loc[indices_train])
        probabilities = pipeline.predict_proba(X.loc[indices_test])[:, 1]
        predictions = (probabilities >= 0.5).astype(int)
        rows.append({
            "Model": name,
            "ROC AUC": roc_auc_score(y.loc[indices_test], probabilities),
            "Accuracy": accuracy_score(y.loc[indices_test], predictions),
            "Recall (fair/poor)": recall_score(y.loc[indices_test], predictions, zero_division=0),
            "Predictors": len(features),
            "Test respondents": len(indices_test),
        })
        fitted[name] = pipeline
    return pd.DataFrame(rows), fitted, {"lifestyle": lifestyle, "circumstance": circumstance}
