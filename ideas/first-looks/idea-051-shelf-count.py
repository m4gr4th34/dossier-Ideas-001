# First count for idea 51: how much data does one public index of datasets inside R packages list?
# Input: datasets.csv from the GitHub repository vincentarelbundock/Rdatasets (commit 1dcc2bf5f955),
# fetched from raw.githubusercontent.com on 2026-12-19.
import sys, pandas as pd
d = pd.read_csv(sys.argv[1])
print('datasets', len(d), 'packages', d.Package.nunique())
for t in (1000, 10000, 100000):
    print('rows >=', t, int((d.Rows >= t).sum()))
print('median rows', int(d.Rows.median()))
print('MetFns listed:', bool((d.Package == 'MetFns').any()))
