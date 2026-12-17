#!/usr/bin/env python3
"""Pool the census CSVs into one table per dataset. Usage: combine.py <dir with census_*.csv>"""
import sys
import pandas as pd
D = sys.argv[1]
t = pd.read_csv(D + "/census_tee2023.csv"); t["set"] = "Tee 2023 (PNAS)"; t["median1"], t["median2"] = t.median_control, t.median_test; t["raw"] = t.sheet.eq("S4F")
r = pd.read_csv(D + "/census_tee2026_raven2025.csv"); r["set"] = r.study.map({"Tee 2026": "Tee 2026 (EMBO Rep)", "Raven 2025": "Raven 2025 (bioRxiv)"}); r["raw"] = True
o = pd.read_csv(D + "/census_cheval2020_ohtsu2021.csv"); o["set"] = o.study.where(o.study == "Cheval 2020", "Ohtsu 2021 " + o.sheet); o["set"] = o["set"].replace({"Cheval 2020": "Cheval 2020 (PNAS)"}); o["raw"] = ~o.sheet.str.contains("normalised")
m = pd.read_csv(D + "/census_more2023_jang2024.csv"); m["set"] = m.study + ", " + m.kind; m["raw"] = False
cols = ["set", "raw", "median1", "median2", "tied", "p_boot", "p_mood", "p_mww"]
a = pd.concat([d[cols] for d in (t, r, o, m)], ignore_index=True)
for c in ("boot", "mood", "mww"): a[c] = a["p_" + c] < 0.05
a["mww_only"] = a.mww & ~a.boot; a["boot_only"] = a.boot & ~a.mww; a["boot_alone"] = a.boot & ~a.mww & ~a.mood
agg = dict(n=("tied", "size"), tied=("tied", "sum"), boot=("boot", "sum"), mood=("mood", "sum"), mww=("mww", "sum"), mww_only=("mww_only", "sum"), boot_only=("boot_only", "sum"))
pd.set_option("display.width", 200)
s = a.groupby("set", sort=False).agg(**agg); print(s.to_string()); print("TOTAL", s.sum().to_dict())
raw = a[a.raw].copy(); raw["size"] = (raw[["median1", "median2"]].max(axis=1) <= 5).map({True: "both medians 5 or under", False: "a median above 5"})
print(raw.groupby("size").agg(**agg).to_string())
raw["size3"] = (raw[["median1", "median2"]].max(axis=1) <= 3).map({True: "both medians 3 or under", False: "a median above 3"})
print(raw.groupby("size3").agg(**agg).to_string())
s.to_csv(D + "/census_summary.csv")
