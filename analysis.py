"""Descriptive BRFSS summaries. Weighted estimates use _LLCPWT."""
import re
import numpy as np
import pandas as pd

MISSING_TERMS = ("don't know", "dont know", "not sure", "refused",
                 "not asked", "missing", "not applicable", "unknown")


def is_nonresponse(value):
    if pd.isna(value):
        return True
    cleaned = re.sub(r"[^a-z0-9 ]+", "", str(value).strip().casefold())
    return not cleaned or any(term in cleaned for term in MISSING_TERMS)


def weighted_response_summary(explorer, variable, weight_variable="_LLCPWT"):
    data = explorer.load_data()
    variable = variable.upper()
    if variable not in data:
        raise KeyError(f"{variable} is not in the dataset.")
    response = explorer.decode_variable(variable, data=data)
    frame = pd.DataFrame({"Response": response, "Weight": pd.to_numeric(
        data[weight_variable.upper()], errors="coerce")})
    frame = frame.loc[~frame["Response"].map(is_nonresponse)]
    frame = frame.loc[frame["Weight"].notna() & (frame["Weight"] > 0)]
    if frame.empty:
        raise ValueError(f"No valid responses for {variable}.")
    grouped = frame.groupby("Response", observed=False)["Weight"].agg(
        Weighted_Count="sum"
    ).reset_index()
    grouped["Weighted_Percent"] = grouped["Weighted_Count"] / grouped["Weighted_Count"].sum() * 100
    counts = frame["Response"].value_counts()
    grouped["Respondent_Count"] = grouped["Response"].map(counts).fillna(0).astype(int)
    grouped.insert(0, "Variable", variable)
    return grouped


def weighted_poor_health_by_group(explorer, group_variable, health_variable="GENHLTH",
                                  weight_variable="_LLCPWT"):
    """Weighted percent with fair/poor health (GENHLTH codes 4 or 5) by group."""
    data = explorer.load_data()
    for col in (group_variable.upper(), health_variable.upper(), weight_variable.upper()):
        if col not in data:
            raise KeyError(f"Required BRFSS column {col} is missing.")
    health = pd.to_numeric(data[health_variable.upper()], errors="coerce")
    group = explorer.decode_variable(group_variable, data=data)
    weights = pd.to_numeric(data[weight_variable.upper()], errors="coerce")
    frame = pd.DataFrame({"Group": group, "PoorHealth": health.isin([4, 5]).astype(float),
                          "Weight": weights})
    frame = frame.loc[frame["Group"].notna() & frame["Weight"].notna() & (frame["Weight"] > 0)]
    frame = frame.loc[~frame["Group"].map(is_nonresponse)]
    out = frame.groupby("Group").apply(
        lambda g: pd.Series({
            "Respondents": len(g),
            "Weighted respondents": g["Weight"].sum(),
            "Fair or poor health (%)": np.average(g["PoorHealth"], weights=g["Weight"]) * 100
        })
    ).reset_index()
    return out.sort_values("Fair or poor health (%)", ascending=False)


def weighted_poor_health_by_factor(explorer, factor_variable, health_variable="GENHLTH",
                                   weight_variable="_LLCPWT", min_n=30):
    """Weighted fair/poor prevalence within each observed factor category."""
    data = explorer.load_data()
    factor_variable = factor_variable.upper()
    health = pd.to_numeric(data[health_variable.upper()], errors="coerce")
    factor = explorer.decode_variable(factor_variable, data=data)
    weights = pd.to_numeric(data[weight_variable.upper()], errors="coerce")
    frame = pd.DataFrame({"Category": factor, "PoorHealth": health.isin([4, 5]).astype(float),
                          "Weight": weights})
    frame = frame.loc[frame["Category"].notna() & frame["Weight"].notna() & (frame["Weight"] > 0)]
    frame = frame.loc[~frame["Category"].map(is_nonresponse)]
    frame = frame.groupby("Category").filter(lambda g: len(g) >= min_n)
    if frame.empty:
        raise ValueError(f"No categories with at least {min_n} usable respondents.")
    out = frame.groupby("Category").apply(
        lambda g: pd.Series({
            "Respondents": len(g),
            "Fair or poor health (%)": np.average(g["PoorHealth"], weights=g["Weight"]) * 100
        })
    ).reset_index()
    return out.sort_values("Fair or poor health (%)", ascending=False)
