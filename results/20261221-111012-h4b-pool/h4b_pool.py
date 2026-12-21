"""Task 7. Replay the stored K5 jobs, independently verify pooled intervals and log stream divergence."""
import json,random,os,shutil
from functools import partial
import numpy as np
from ..results import new_run,save,RESULTS
from .repetition import Job,run_job,Sampler,job_corpus,shuffle_within_lines,unit_lines
from .common import pmap
M=('rep1_excess','rep2_excess')
def quantile(rows,m):
    return np.quantile([v for row in rows for v in row[m]],[.025,.5,.975]).tolist()
def jobs(n):
    return [Job('tablets','raw','unmasked',1000,False,n),
            Job('ref','fin_chant','word',1000,False,n),Job('ref','fin_chant','word',1000,False,n,blank_breaks=True)]
def divergence(n):
    a,b=jobs(n)[1:]
    samplers=[Sampler(job_corpus(j)) for j in (a,b)]
    rng=[random.Random(f'repetition:{n}:{j.key}') for j in (a,b)]
    for i in range(1000):
        draws=[unit_lines(s.replicate(1500,6,r)) for s,r in zip(samplers,rng)]
        if [w for l in draws[0] for w in l]!=[w for l in draws[1] for w in l]:return i+1
        for lines,r in zip(draws,rng):shuffle_within_lines(lines,r)
    return None
def check(p):
    d=json.loads((p/'k5_margin.json').read_text())
    seeds=d['config']['seeds']
    draws=[r['real'] for r in pmap(partial(run_job,n_tokens=1500,n_chunks=6),[j for n in seeds for j in jobs(n)],n_workers=os.cpu_count())]
    groups={name:draws[i::3] for i,name in enumerate(('tablets','original','blank'))}
    pooled={k:{m:quantile(rows,m) for m in M} for k,rows in groups.items()}
    hit=lambda a,b:all(a[m][0]<=b[m][2] and a[m][2]>=b[m][0] for m in M)
    for a in ('original','blank'):
        assert hit(pooled[a],pooled['tablets'])==d[a]['pooled_yes']
        for m in M:
            assert pooled[a][m][2]==d[a]['pooled'][m]['ref_hi']
            assert pooled['tablets'][m][0]==d[a]['pooled'][m]['tablets_lo']
        one=lambda r:{m:quantile([r],m) for m in M}
        assert [hit(one(t),one(r)) for t,r in zip(groups['tablets'],groups[a])]==d[a]['per_seed']
    print(p.name,pooled,flush=True)
    return pooled
def main():
    checks={p.name:check(p) for p in sorted(RESULTS.glob('*-k5-margin'))}
    diff={n:divergence(n) for n in range(6)}
    print(diff)
    run=new_run('h4b-pool',dict(interval_order=['lo','median','hi'],seeds=[list(range(100,140)),list(range(200,240))],stream_seeds=list(diff)))
    save(run,'checks.json',dict(pooled=checks,first_unequal_window_draw=diff))
    shutil.copyfile(__file__,run/'h4b_pool.py')
    save(run,'report.md',"""# Raw K5 pooled interval check

Test A distorted LOLO 0.78 [0.61, 0.92], chance 0.33. All stored per-seed decisions and pooled endpoints match.
See checks.json for 95% intervals and [review](../../research/reviews/2026-12-21-H4b-seeds345.md) for limits.
To reproduce place h4b_pool.py in rongolab/experiments at 6c04a5f with both margin runs and run python -m rongolab.experiments.h4b_pool.
""")
    print(run)
if __name__=='__main__':main()
