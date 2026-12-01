#!/usr/bin/env python3
"""Phase 15 selected-result audit. Run: python phase15_reproduce.py /path/to/data
Requires pandas, numpy, statsmodels; optional pdftotext for PDF candidate totals.
This is not the full Phase 01–14 raw-data processing pipeline.
"""

import sys, itertools, pathlib, shutil, subprocess, re
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf

D = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
read = lambda f: pd.read_csv(D / f)
d = read("phase11_district_decomposition.csv").set_index("district")
h = read("phase11_historical_standardization.csv").set_index("year")
s = read("phase14_five_elections_summary.csv")
c = read("phase14_district_mayor_council.csv")
p = read("phase10_education_election_panel.csv").query("analysis10 == True").copy()
assert len(d) == 29 and len(p) == 478
five = ["板橋區", "三重區", "新莊區", "蘆洲區", "五股區"]
top = d.std14_margin.nsmallest(5).index.tolist()
hard = d.std14_margin.nlargest(5).index.tolist()
for y in [14, 18, 26]:
    for a, b in [("g", "G"), ("k", "K"), ("V", "V"), ("C", "C"), ("E", "E")]:
        assert d[f"{a}{y}"].sum() == h.loc[2000 + y, b], (y, a)
print("City totals reconcile (2014, 2018, 2026).")
# Raw PDF district rows: candidate votes and valid votes, not full village/turnout audit.
if shutil.which("pdftotext"):
    for y, fn, cols in [
        (
            14,
            "103年新北市市長選舉候選人在各里得票數一覽表.pdf",
            ["g14", "o14", "k14", "V14"],
        ),
        (18, "表4候選人得票數一覽表--村里.pdf", ["g18", "k18", "V18"]),
        (26, "表4候選人得票數一覽表--村里(1).pdf", ["g26", "o26", "k26", "V26"]),
    ]:
        if not (D / fn).exists():
            continue
        lines = (
            subprocess.check_output(["pdftotext", "-layout", str(D / fn), "-"])
            .decode()
            .splitlines()
        )
        for district, r in d.iterrows():
            targets = [int(r[k]) for k in cols]
            assert any(
                [
                    int(t.replace(",", ""))
                    for t in re.findall(r"\d[\d,]*", l.lstrip()[len(district) :])
                ][: len(targets)]
                == targets
                for l in lines
                if l.lstrip().startswith(district + " ")
            ), (y, district)
        print(f"{2000+y}: 29/29 district raw PDF candidate/valid totals match")
# Raw candidate rows: district party sums and valid vote totals.
for y in [2010, 2014, 2018, 2022, 2026]:
    fn = f'縣市議員_{"2009-10" if y==2010 else y}_新北市.csv'
    a = read(fn)
    g = a.groupby(["鄉鎮市區", "政黨"]).得票數.sum().unstack(fill_value=0)
    ref = c[c.year == y].set_index("district").reindex(g.index)
    for k, party in [("cG", "民主進步黨"), ("cK", "中國國民黨"), ("cW", "台灣民眾黨")]:
        assert np.allclose(ref[k], g[party] if party in g else 0), (y, k)
    assert np.allclose(ref.cV, g.sum(axis=1)), y
    print(f"{y}: raw council district aggregates match")
for y in [2012, 2016, 2020, 2024]:
    a = read(f"立委不分區政黨票_{y}_新北市.csv")
    g = a.groupby(["鄉鎮市區", "政黨"]).得票數.sum().unstack(fill_value=0)
    z = str(y)[-2:]
    ref = d.reindex(g.index)
    for k, party in [("pg", "民主進步黨"), ("pk", "中國國民黨"), ("pw", "台灣民眾黨")]:
        assert np.allclose(ref[k + z], g[party] if party in g else 0), (y, k)
    assert np.allclose(ref["pv" + z], g.sum(axis=1)), y
    print(f"{y}: raw party list district aggregates match")
a = (
    read("縣市長_2022_新北市.csv")
    .groupby(["鄉鎮市區", "政黨"])
    .得票數.sum()
    .unstack(fill_value=0)
)
for k, party in [("pg22", "民主進步黨"), ("pk22", "中國國民黨")]:
    assert np.allclose(d.reindex(a.index)[k], a[party])
print("2022 raw mayor district candidate totals match.")
# Shapley contributions for all 24 factor-replacement orders.
for party in ["g", "k"]:
    old = np.array([d.E14, d.C14 / d.E14, d.V14 / d.C14, d[party + "14"] / d.V14]).T
    new = np.array([d.E26, d.C26 / d.E26, d.V26 / d.C26, d[party + "26"] / d.V26]).T
    out = np.zeros_like(old, dtype=float)
    for order in itertools.permutations(range(4)):
        x = old.copy()
        for j in order:
            prev = x.prod(axis=1)
            x[:, j] = new[:, j]
            out[:, j] += (x.prod(axis=1) - prev) / 24
    assert np.allclose(out.sum(axis=1), d[party + "26"] - d[party + "14"])
    assert np.allclose(out, d[[party + "_" + k + "_shapley" for k in "ETQS"]])
    print(party, "Shapley totals", out.sum(axis=0).round(3))
# Historical and exploratory groups, positive margin = DPP lead.
for name, group in [
    ("research-five", five),
    ("2014 standardized top-five", top),
    ("2014 standardized hard-five", hard),
]:
    z = d.loc[group]
    N = z.g26 + z.k26
    m14 = (z.g14 - z.k14) / (z.g14 + z.k14)
    m26 = (z.g26 - z.k26) / N
    print(
        name,
        group,
        "raw 14/26",
        int((z.g14 - z.k14).sum()),
        int((z.g26 - z.k26).sum()),
        "standardized DPP margin change",
        float((N * (m26 - m14)).sum()),
    )
# RMCG identity.
assert np.allclose(s.gapK_minus_G, s.c_marginE - s.m_marginE)
print(
    s[["year", "scope", "m_marginE", "c_marginE", "gapK_minus_G"]].to_string(
        index=False
    )
)
# Two main HC3 model refits; spatial covariance not reconstructed here.
models = [
    (
        "W2",
        "white24 ~ mig_pre24 + s20_29_11212 + s30_39_11212 + s65_100_11212 + pr12 + edu112 + C(district)",
        "pv24",
    ),
    (
        "S2",
        "swing ~ mig + pr12 + mig:pr12 + growth + effdelta + party_swing + d20_29 + d30_39 + d65_100 + white24 + edu108 + edudelta + C(district)",
        "E26",
    ),
]
ref = read("phase10_spatial_models.csv")
for name, formula, weight in models:
    m = smf.wls(formula, p, weights=p[weight]).fit(cov_type="HC3")
    t = ref[ref.model == name].set_index("variable")
    assert np.allclose(m.params.reindex(t.index), t.beta)
    assert np.allclose(m.pvalues.reindex(t.index), t.p_HC3)
    assert np.allclose(m.rsquared, t.r2)
    print(name, "n", int(m.nobs), "R2", m.rsquared)
    print(pd.DataFrame({"beta": m.params, "HC3_p": m.pvalues}).to_string())
print("Selected checks PASS; no claim of full raw-data or causal verification.")
