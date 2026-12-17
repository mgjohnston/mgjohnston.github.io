#!/usr/bin/env python3
"""The three tests on every two-group comparison in two open datasets from papers that cite
Johnston & Faulkner 2021: More et al. 2023 (osf.io/z78hk) and Jang et al. 2024 (osf.io/uw6a7).
Participant IDs and free-text columns are dropped before anything is analysed.
Usage: more2023_jang2024.py <Messaging...sav> <eram_OSF.xlsx> <venec_OSF.xlsx>  (needs pyreadstat)"""
import sys
import numpy as np, pandas as pd, pyreadstat
from scipy import stats

rng = np.random.default_rng(2026)
NBOOT = 5000

def boot_p(x, y):
    d = np.median(x) - np.median(y)
    bx = np.median(x[rng.integers(0, x.size, (NBOOT, x.size))], axis=1)
    by = np.median(y[rng.integers(0, y.size, (NBOOT, y.size))], axis=1)
    return ((np.abs(bx - by - d) >= abs(d)).sum() + 1) / (NBOOT + 1)

def row(study, comp, var, phase, x, y):
    x, y = x[~np.isnan(x)], y[~np.isnan(y)]
    nd = len(np.unique(np.concatenate([x, y])))
    try: pm = stats.median_test(x, y)[1]
    except ValueError: pm = 1.0          # every value on one side of the pooled median
    return dict(study=study, comparison=comp, variable=var, measured=phase, n1=x.size, n2=y.size,
                distinct=nd, kind="few values" if nd <= 10 else "many values",
                median1=np.median(x), median2=np.median(y), tied=bool(np.median(x) == np.median(y)),
                p_boot=boot_p(x, y), p_mood=pm,
                p_mww=stats.mannwhitneyu(x, y, method="asymptotic").pvalue)

rows = []
# ---- More et al. 2023: four randomised message groups ----
df, _ = pyreadstat.read_sav(sys.argv[1],
                            usecols=None)
df = df.drop(columns=["PROLIFIC_PID", "Attention_Check1", "Novel_Information1"])
before = ([f"GCEQ_{i}" for i in range(1, 9)] + [f"BSS_{i}" for i in range(1, 11)] +
          ["IPAQ_Mod_Days", "IPAQ_Vig_Days", "IPAQ_Mod_Mins", "MET_Minutes_Baseline",
           "GCEQ_Appearance_AVG", "GCEQ_Health_AVG", "BSS_AVG"])
after = ([f"Risk_Perception_{i}" for i in range(1, 11)] + [f"Anger_{i}" for i in range(1, 5)] +
         [f"Threat_Freedom_{i}" for i in range(1, 5)] + [f"Derogation_{i}" for i in range(1, 5)] +
         [f"Aff_Instru_Attitudes_{i}" for i in range(1, 7)] +
         ["Exercise_Intention", "W1_Moderate_Days", "W1_Vigorous_Days", "W1_Moderate_Minutes", "W1_MET_Minutes",
          "RISK_Health_AVG", "RISK_Appearance_AVG", "Anger_AVG", "FreedomThreat_AVG", "Derrogation_AVG",
          "AffectiveAttitude_AVG", "InstrumentalAttitude_AVG"])
comps = [("appearance v health", df.AppearanceORHealthGroup == 1, df.AppearanceORHealthGroup == 2),
         ("health arm: loss v gain", df.Health_Group == 1, df.Health_Group == 2),
         ("appearance arm: loss v gain", df.Appearance_Group == 1, df.Appearance_Group == 2)]
for name, a, b in comps:
    for phase, vs in (("before the message", before), ("after the message", after)):
        for v in vs:
            rows.append(row("More 2023", name, v, phase, df.loc[a, v].to_numpy(float), df.loc[b, v].to_numpy(float)))

# ---- Jang et al. 2024: follicular v luteal, one visit at a time ----
e = pd.read_excel(sys.argv[2])
v = pd.read_excel(sys.argv[3])
evars = ["e", "p"] + [c for c in e.columns if c.startswith("ERAM_")]
vvars = [c for c in v.columns if c.startswith("Hu_")]
for d, vs, tag in ((e, evars, "ERAM"), (v, vvars, "VENEC")):
    for t in (1, 2):
        a, b = (d.t == t) & (d.foll1 == 1), (d.t == t) & (d.foll1 == 0)
        for c in vs:
            rows.append(row("Jang 2024", f"visit {t}: follicular v luteal", c, tag,
                            d.loc[a, c].to_numpy(float), d.loc[b, c].to_numpy(float)))

R = pd.DataFrame(rows)
R.to_csv("census_more2023_jang2024.csv", index=False)

def summ(g):
    s = lambda c: int((g[c] < 0.05).sum())
    return pd.Series({"comparisons": len(g), "medians tied": int(g.tied.sum()),
                      "boot<.05": s("p_boot"), "Mood<.05": s("p_mood"), "MWW<.05": s("p_mww"),
                      "MWW only": int(((g.p_mww < .05) & (g.p_boot >= .05)).sum()),
                      "boot only": int(((g.p_boot < .05) & (g.p_mww >= .05)).sum())})
pd.set_option("display.width", 220)
print(R.groupby(["study", "kind"]).apply(summ, include_groups=False).to_string())
print()
m = R[R.study == "More 2023"]
print(m.groupby(["measured", "kind"]).apply(summ, include_groups=False).to_string())
print()
print("n per group:", R.groupby("study")[["n1", "n2"]].agg(["min", "max"]).to_string())
