#!/usr/bin/env python3
"""Analyze village-level Taipei migration and 2024 KMT party-list vote share."""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "processed"
PANEL = PROCESSED / "phase10_education_election_panel.csv"
CORRELATIONS_OUT = PROCESSED / "phase15_kmt_migration_correlations.csv"
MODEL_OUT = PROCESSED / "phase15_kmt_migration_model.csv"

DISTRICTS = ["板橋區", "三重區", "新莊區", "蘆洲區", "五股區", "新店區", "永和區"]
AGE_CONTROLS = ["s20_29_11212", "s30_39_11212", "s65_100_11212"]


def holm_adjust(pvalues):
    """Return Holm-adjusted p-values in the original order."""
    values = np.asarray(pvalues, dtype=float)
    order = np.argsort(values)
    adjusted = np.empty_like(values)
    running = 0.0
    count = len(values)
    for rank, index in enumerate(order):
        running = max(running, (count - rank) * values[index])
        adjusted[index] = min(running, 1.0)
    return adjusted


def partial_correlation(frame, x_name, y_name, controls):
    """Pearson partial correlation after OLS-residualizing x and y."""
    columns = [x_name, y_name, *controls]
    data = frame[columns].dropna()
    design = np.column_stack([np.ones(len(data)), data[controls].to_numpy(dtype=float)])
    x = data[x_name].to_numpy(dtype=float)
    y = data[y_name].to_numpy(dtype=float)
    x_resid = x - design @ np.linalg.lstsq(design, x, rcond=None)[0]
    y_resid = y - design @ np.linalg.lstsq(design, y, rcond=None)[0]
    r = float(np.corrcoef(x_resid, y_resid)[0, 1])
    degrees = len(data) - len(controls) - 2
    statistic = r * np.sqrt(degrees / max(1.0 - r**2, np.finfo(float).eps))
    pvalue = float(2 * stats.t.sf(abs(statistic), degrees))
    return len(data), r, pvalue


def weighted_hc3(frame, outcome, predictors, weight):
    """Fit WLS and return coefficients with HC3 normal-approximation p-values."""
    dummies = pd.get_dummies(
        frame["district"], prefix="district", drop_first=True, dtype=float
    )
    design = pd.concat(
        [
            pd.Series(1.0, index=frame.index, name="Intercept"),
            frame[predictors].astype(float),
            dummies,
        ],
        axis=1,
    )
    x = design.to_numpy(dtype=float)
    y = frame[outcome].to_numpy(dtype=float)
    weights = frame[weight].to_numpy(dtype=float)
    root_weight = np.sqrt(weights)
    x_weighted = x * root_weight[:, None]
    y_weighted = y * root_weight
    bread = np.linalg.inv(x_weighted.T @ x_weighted)
    beta = bread @ x_weighted.T @ y_weighted
    residual_weighted = y_weighted - x_weighted @ beta
    leverage = np.einsum("ij,jk,ik->i", x_weighted, bread, x_weighted)
    adjusted = residual_weighted / (1.0 - leverage)
    meat = x_weighted.T @ (x_weighted * adjusted[:, None] ** 2)
    covariance = bread @ meat @ bread
    standard_error = np.sqrt(np.diag(covariance))
    z_value = beta / standard_error
    pvalue = 2 * stats.norm.sf(np.abs(z_value))
    fitted = x @ beta
    weighted_mean = np.average(y, weights=weights)
    r2 = 1.0 - np.sum(weights * (y - fitted) ** 2) / np.sum(
        weights * (y - weighted_mean) ** 2
    )
    return design.columns, beta, standard_error, pvalue, float(r2)


def main():
    panel = pd.read_csv(PANEL)
    panel = panel.loc[panel["analysis10"] == True].copy()  # noqa: E712
    if len(panel) != 478:
        raise ValueError(f"Expected 478 complete villages, found {len(panel)}")

    panel["kmt24"] = panel["pk24"] / panel["pv24"] * 100
    rows = []
    for district in DISTRICTS:
        subset = panel.loc[panel["district"] == district]
        raw = subset[["mig_pre24", "kmt24"]].dropna()
        raw_result = stats.pearsonr(raw["mig_pre24"], raw["kmt24"])
        n, partial_r, partial_p = partial_correlation(
            subset, "mig_pre24", "kmt24", AGE_CONTROLS
        )
        rows.append(
            {
                "district": district,
                "n": n,
                "raw_r": float(raw_result.statistic),
                "raw_p": float(raw_result.pvalue),
                "partial_r": partial_r,
                "partial_p": partial_p,
            }
        )

    correlations = pd.DataFrame(rows)
    correlations["raw_holm"] = holm_adjust(correlations["raw_p"])
    correlations["partial_holm"] = holm_adjust(correlations["partial_p"])
    correlations.to_csv(CORRELATIONS_OUT, index=False, encoding="utf-8")

    predictors = ["mig_pre24", *AGE_CONTROLS, "pr12", "edu112"]
    variables, beta, standard_error, pvalue, r2 = weighted_hc3(
        panel, "kmt24", predictors, "pv24"
    )
    model_table = pd.DataFrame(
        {
            "model": "KMT-W2",
            "n": len(panel),
            "r2": r2,
            "variable": variables,
            "beta": beta,
            "se_HC3": standard_error,
            "p_HC3": pvalue,
        }
    )
    model_table.to_csv(MODEL_OUT, index=False, encoding="utf-8")

    migration = model_table.loc[model_table["variable"] == "mig_pre24"].iloc[0]
    print(correlations.to_string(index=False))
    print(
        f"KMT-W2 n={len(panel)} R2={r2:.6f} "
        f"migration_beta={migration.beta:.6f} migration_HC3_p={migration.p_HC3:.6g}"
    )
    print(f"Wrote {CORRELATIONS_OUT.relative_to(ROOT)}")
    print(f"Wrote {MODEL_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
