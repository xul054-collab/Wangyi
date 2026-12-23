"""把 data/ 下的 CSV 导入 SQLite（ncm.db），运行 sql/analysis.sql，并计算 A/B 实验样本量。"""
import glob, os, sqlite3
from math import ceil, sqrt
from statistics import NormalDist
import pandas as pd

con = sqlite3.connect("ncm.db")
for f in glob.glob("data/*.csv"):
    pd.read_csv(f).to_sql(os.path.basename(f)[:-4], con, if_exists="replace", index=False)

sql = open("sql/analysis.sql", encoding="utf-8").read()
for q in [s for s in sql.split(";") if "SELECT" in s]:
    print(pd.read_sql(q, con).to_string(index=False), "\n")

# 双比例检验每组样本量：双侧 alpha=0.05，功效 80%（基线为假设值，仅用于说明方法）
z = NormalDist().inv_cdf
def n_per_group(p, rel):
    p2 = p * (1 + rel); pb = (p + p2) / 2
    return ceil((z(0.975) * sqrt(2 * pb * (1 - pb)) + z(0.8) * sqrt(p * (1 - p) + p2 * (1 - p2))) ** 2 / (p2 - p) ** 2)

for p in (0.30, 0.05, 0.02):
    print(f"基线 {p:.0%}:", [n_per_group(p, r) for r in (0.03, 0.05, 0.10)])
