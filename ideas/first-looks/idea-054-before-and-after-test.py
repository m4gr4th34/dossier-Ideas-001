# Idea 54 first test: which judgments made BEFORE an idea is executed predict how experts rate it AFTER execution?
# Data: public expert reviews released with two studies (GitHub NoviScl/AI-Researcher, commit e5dd05a):
#   reviews_ideation (337 reviews of 147 ideas, before execution) and reviews_execution (181 reviews of the 43 executed ideas).
# WRITTEN BEFORE THE RUN (19 Dec 2026, about 16:20 PT), after reading only the column names and the counts. Run once.
# Unit: one executed idea (43). Scores are averaged over an idea's reviewers. Because the two conditions (AI-written, human-written)
# differ in level before and after, every score is centred on its condition mean first, so a correlation cannot come from that gap.
# Outcome: the mean overall score AFTER execution. Rank correlations (Spearman), 95% intervals by bootstrap over ideas (5,000).
# P1: the feasibility score before execution predicts the outcome: rho > 0 with the interval excluding zero.
# P2: the novelty score before execution does not: rho at or below +0.10.
# P3: disagreement before execution (standard deviation of the reviewers' overall scores) predicts how far the mean overall
#     score moves, in absolute value, from before to after: rho > 0 with the interval excluding zero.
# P4: feasibility plus expected effectiveness before execution predicts the outcome better than the overall score before execution
#     (a higher rho; the interval of the difference is reported, not required to exclude zero).
# Honest expectation, stated in advance: with 43 ideas only a rho of roughly 0.3 or more can exclude zero.
import json, sys
import numpy as np, pandas as pd
from scipy import stats
base = sys.argv[1]
a = pd.DataFrame(json.load(open(base + '/reviews_ideation/data_points_all_anonymized.json')))
b = pd.DataFrame(json.load(open(base + '/reviews_execution/data_points_all_execution.json')))
common = sorted(set(a.idea_id) & set(b.idea_id)); a = a[a.idea_id.isin(common)]; b = b[b.idea_id.isin(common)]
pre_m = ['novelty_score', 'feasibility_score', 'effectiveness_score', 'excitement_score', 'overall_score']
for c in pre_m: a[c] = pd.to_numeric(a[c], errors='coerce')
for c in ['novelty_score', 'excitement_score', 'soundness_score', 'effectiveness_score', 'overall_score']: b[c] = pd.to_numeric(b[c], errors='coerce')
cond = a.groupby('idea_id').condition.first()
pre = a.groupby('idea_id')[pre_m].mean(); pre['sd_overall'] = a.groupby('idea_id').overall_score.std(ddof=0); pre['n_rev'] = a.groupby('idea_id').size()
post = b.groupby('idea_id')[['overall_score', 'effectiveness_score', 'novelty_score', 'excitement_score', 'soundness_score']].mean().add_prefix('post_')
d = pre.join(post).join(cond); d['feas_plus_eff'] = d.feasibility_score + d.effectiveness_score
d['abs_move'] = (d.post_overall_score - d.overall_score).abs(); d['move'] = d.post_overall_score - d.overall_score
print('executed ideas', len(d), d.condition.value_counts().to_dict(), '| reviews before', len(a), 'after', len(b))
print('mean overall before / after by condition:'); print(d.groupby('condition')[['overall_score', 'post_overall_score', 'move']].mean().round(2).to_string())
cen = d.copy()
for c in [x for x in d.columns if x not in ('condition', 'n_rev')]: cen[c] = d[c] - d.groupby('condition')[c].transform('mean')
rng = np.random.default_rng(1); idx = np.arange(len(cen)); boots = [rng.choice(idx, len(idx)) for _ in range(5000)]
def rho(x, y, df=cen):
    r = stats.spearmanr(df[x], df[y]).statistic
    bs = np.array([stats.spearmanr(df[x].values[i], df[y].values[i]).statistic for i in boots]); bs = bs[~np.isnan(bs)]
    return r, np.percentile(bs, 2.5), np.percentile(bs, 97.5), bs
print('== rank correlation of each before-execution score with the overall score after execution (condition-centred, 43 ideas)')
res = {}
for x in pre_m + ['feas_plus_eff', 'sd_overall']:
    r, lo, hi, bs = rho(x, 'post_overall_score'); res[x] = (r, lo, hi, bs); print(f'{x:22s} rho {r:+.2f} (95% {lo:+.2f} to {hi:+.2f})')
r, lo, hi, _ = res['feasibility_score']; print('P1 feasibility predicts the outcome (rho > 0, interval excludes zero):', 'MET' if (r > 0 and lo > 0) else 'NOT MET')
r, lo, hi, _ = res['novelty_score']; print('P2 novelty does not (rho <= +0.10):', 'MET' if r <= 0.10 else 'NOT MET')
r3, lo3, hi3, _ = rho('sd_overall', 'abs_move'); print(f'P3 disagreement before vs absolute move: rho {r3:+.2f} (95% {lo3:+.2f} to {hi3:+.2f}):', 'MET' if (r3 > 0 and lo3 > 0) else 'NOT MET')
df = res['feas_plus_eff'][3][:4990] - res['overall_score'][3][:4990] if len(res['feas_plus_eff'][3]) >= 4990 and len(res['overall_score'][3]) >= 4990 else None
dr = res['feas_plus_eff'][0] - res['overall_score'][0]
print(f'P4 feasibility+effectiveness minus overall-before, difference in rho: {dr:+.2f}' + (f' (95% {np.percentile(df,2.5):+.2f} to {np.percentile(df,97.5):+.2f})' if df is not None else '') + ':', 'MET' if dr > 0 else 'NOT MET')
print('== not predictions, printed for the record')
r, lo, hi, _ = rho('sd_overall', 'move'); print(f'disagreement before vs signed move: rho {r:+.2f} (95% {lo:+.2f} to {hi:+.2f})')
for cnd in ('AI', 'Human'):
    sub = cen[cen.condition == cnd]
    print(cnd, 'ideas', len(sub), ' '.join(f"{x.split('_')[0]} {stats.spearmanr(sub[x], sub.post_overall_score).statistic:+.2f}" for x in pre_m))
raw = d; print('uncentred, all 43:', ' '.join(f"{x.split('_')[0]} {stats.spearmanr(raw[x], raw.post_overall_score).statistic:+.2f}" for x in pre_m))
print('before-execution reviews per executed idea:', d.n_rev.value_counts().sort_index().to_dict())
