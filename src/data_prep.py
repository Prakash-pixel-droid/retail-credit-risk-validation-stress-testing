import numpy as np, pandas as pd

BASE = r"C:\Users\prakash\Documents\retail-credit-risk-validation-stress-testing\data\raw"

ORIG_COLS = ["fico","first_pay_date","first_time_buyer","maturity_date","msa",
 "mi_pct","units","occupancy","cltv","dti","orig_upb","ltv","int_rate",
 "channel","prepay_penalty","amort_type","state","prop_type","zip3",
 "loan_id","purpose","term","n_borrowers","seller","super_conforming",
 "pre_harp_id","special_program","harp","valuation_method","interest_only","vantage"]

def load_vintage(yr, window=24):
    """Window = months after the FIRST PAYMENT DATE (from the origination file).
    The file's loan_age restarts after modifications, and some loans enter the
    data late, so neither loan_age nor the first record is a reliable clock."""
    orig = pd.read_csv(f"{BASE}\\sample_{yr}\\sample_orig_{yr}.txt", sep="|", header=None,
                       names=ORIG_COLS, dtype={"loan_id": str, "zip3": str})
    orig["fp_m"] = (orig["first_pay_date"] // 100) * 12 + orig["first_pay_date"] % 100

    perf = pd.read_csv(f"{BASE}\\sample_{yr}\\sample_perf_{yr}.txt", sep="|", header=None,
                       usecols=[0, 1, 3], names=["loan_id", "period", "delinq_status"],
                       dtype={"loan_id": str, "delinq_status": str})
    perf["dq"] = pd.to_numeric(perf["delinq_status"], errors="coerce")
    perf.loc[perf["delinq_status"] == "RA", "dq"] = 99
    perf["pm"] = (perf["period"] // 100) * 12 + perf["period"] % 100
    perf = perf.merge(orig[["loan_id", "fp_m"]], on="loan_id", how="inner")
    perf["age"] = perf["pm"] - perf["fp_m"]
    perf = perf[perf["age"] <= window]

    n_obs = perf.groupby("loan_id").size().rename("n_obs")
    n_before = len(orig)
    orig = orig.merge(n_obs, on="loan_id", how="left")
    orig["n_obs"] = orig["n_obs"].fillna(0).astype(int)
    orig = orig[orig["n_obs"] > 0].copy()               # exclude loans never observed in the window
    orig["excluded_in_vintage"] = n_before - len(orig)

    flag = (perf.groupby("loan_id")["dq"].max() >= 3).astype(int).rename("default_24m")
    orig = orig.merge(flag, on="loan_id", how="left")
    orig["default_24m"] = orig["default_24m"].fillna(0).astype(int)
    orig["vintage"] = yr

    fd = perf.loc[perf["dq"] >= 3].groupby("loan_id")["period"].min().rename("fd")
    perf = perf.join(fd, on="loan_id")
    at_risk = perf[perf["fd"].isna() | (perf["period"] <= perf["fd"])].copy()
    at_risk["is_def"] = (at_risk["period"] == at_risk["fd"]).astype(int)
    panel = at_risk.groupby("period")["is_def"].agg(new_defaults="sum", at_risk="count").reset_index()
    panel["hazard"] = panel["new_defaults"] / panel["at_risk"]
    panel["vintage"] = yr
    return orig, panel
