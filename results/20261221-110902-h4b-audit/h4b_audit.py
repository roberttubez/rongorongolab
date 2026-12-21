"""Task 7. Place in rongolab/experiments, run with python -m rongolab.experiments.h4b_audit
from 6c04a5f with the six reviewer outputs in results/. Uses existing samples only."""
import json, hashlib, re, shutil, sys
import numpy as np
from ..results import new_run, save, RESULTS as R, ROOT
from ..corpus import genre as g
import rongolab
def read(p):
    return json.loads(p.read_text())
def find(pattern):
    a, = R.glob(pattern)
    return a
def q(x):
    x=np.asarray(x,float)
    return np.quantile(x[np.isfinite(x)], [.025,.5,.975]).tolist()
def iv(d):
    return [d[k] for k in ('lo','median','hi')]
def ratio(x,y):
    return q([a/b for a,b in zip(x,y,strict=True) if a is not None and b])
def flags(d, prefix=''):
    out={}
    for k,v in d.items():
        if type(v)==bool: out[prefix+k]=v
        if type(v)==dict: out.update(flags(v,prefix+k+'/'))
    return out
def checkiv(x,d):
    np.testing.assert_allclose(x,iv(d),rtol=0,atol=1e-12)
V=['raw','clean','simple']
A=['original','blank','cleaning','both']
M=['rep1_excess','rep2_excess']
G=['rap','mri_chant','haw_chant','quz_ritual','fin_chant']
T=lambda v:f'tablets/{v}/unmasked'
S=lambda c:f'ref/{c}/syllable'
def arm(raw,d,summary):
    refs=[k for k in raw if k.endswith('/syllable')]
    assert len(refs)==20
    def x(k,m,s='real'):return np.array(raw[k][s][m],float)
    def bounds(k,m,s='real'):return q(x(k,m,s))
    for k,r in summary.items():
        assert r['substitution_invariant']
        for m in M:
            for s in ['real','shuffled']:
                checkiv(bounds(k,m,s),r[m+('_shuffled' if s=='shuffled' else '')])
    f={}
    res={}
    best=max(G[:3],key=lambda c:bounds(S(c),M[1])[1])
    control=ratio(x(S('fin_chant'),M[1]),x(S(best),M[1]))
    top=max(refs,key=lambda k:bounds(k,M[0],'shuffled')[2])
    for v in V:
        z=d[v]
        t=T(v)
        mask=f'tablets/{v}/calendar_masked'
        r={}
        for c,l,b in [('quz_ritual','SA','B1'),('fin_chant','C','B2')]:
            y=ratio(x(S(c),M[1]),x(t,M[1]))
            checkiv(y,z['K1'][f'R_{l}_rep2'])
            f[v+'/K1/genre_rejected_by_'+('SA' if l=='SA' else 'control')]=y[2]<.5
            r[b]=y
        r['genre_ratio_hi']={c:[ratio(x(S(c),m),x(t,m))[2] for m in M] for c in G}
        f[v+'/S1/genre_sufficient']=any(min(r['genre_ratio_hi'][c])>=1 for c in G[-2:])
        r['K5_actual_overlap']=[]
        r['K2top']=[]
        for m in M:
            cnt=sum(q(x(S(c),m)-x(S(u),m))[0]>0 for c,u in zip(G[1:],['mri','haw','quz','fin']))
            f[v+'/G1/genre_raises_repetition/'+m]=cnt>=3
            high=max(refs,key=lambda k:bounds(k,m)[2])
            r['K2top'].append(high)
            diff=q(x(t,m)-x(mask,m))
            checkiv(diff,z['K2'][m]['drop'])
            assert z['K2'][m]['most_repetitive_ref']==high.split('/')[1]
            f[v+'/K2/'+m+'/calendar_contributes']=not diff[0]<=0<=diff[2]
            aa,bb=bounds(mask,m),bounds(high,m)
            f[v+'/K2/'+m+'/calendar_explains']=aa[0]<=bb[2] and bb[0]<=aa[2]
            f[v+'/K3/'+m+'/persists']=aa[0]>bb[2]
            f[v+'/K6/'+m+'/sequential']=ratio(x(t,m),x(t,m,'shuffled'))[0]>1
            for c in G:
                f[v+'/K5/'+m+'/'+c]=bounds('ref/'+c+'/word',m)[2]>=bounds(t,m)[0]
        for c in G:
            if all(bounds('ref/'+c+'/word',m)[2]>=bounds(t,m)[0] and bounds('ref/'+c+'/word',m)[0]<=bounds(t,m)[2] for m in M):
                r['K5_actual_overlap'].append(c)
        f[v+'/K5/compatible_any']=any(all(f[v+'/K5/'+m+'/'+c] for m in M) for c in G)
        assert f[v+'/K5/compatible_any']==bool(r['K5_actual_overlap'])
        f[v+'/K3/persists_any']=any(f[v+'/K3/'+m+'/persists'] for m in M)
        f[v+'/K4/count_like']=bounds(t,'long_run_share')[0]>max(bounds(k,'long_run_share')[2] for k in refs)
        checkiv(control,z['rule4']['kalevala_vs_best_polynesian_rep2'])
        f[v+'/rule4/control_does_as_well']=control[0]<=1<=control[2]
        r['rule4']=[best,control]
        r['K5']=[(bounds(t,m),bounds('ref/fin_chant/word',m)) for m in M]
        r['B5']=[bounds(t,M[0],'shuffled'),top,bounds(top,M[0],'shuffled')]
        res[v]=r
    assert f==flags(d),set(f.items())^set(flags(d).items())
    return res,f
def secondary(raw,h):
    refs=h['texts']
    poly=[c for c in refs if refs[c]['group']=='polynesian']
    other=[c for c in refs if c not in poly]
    def series(k,m,s='real'):return np.array(raw[k][s][m],float)
    def info(k):
        a={'types':h['summary'][k]['n_types_text']}
        for m,p in zip(M,['rep1','rep2']):
            x,y=series(k,m),series(k,m,'shuffled')
            a[p]=q(series(k,p))
            a[m]=q(x)
            a[m+'_shuffled']=q(y)
            a[m+'_adjacency_ratio']=ratio(x,y)
            for name in [p,m,m+'_shuffled',m+'_adjacency_ratio']:
                checkiv(a[name],h['summary'][k][name])
            a[m+'_retained_minus_lost']=q(2*y-x-1)
        if raw[k]['distorted']:
            a['distorted_AA']=q(series(k,'rep1','distorted'))
        return a
    z={c:info(S(c)) for c in refs}
    for v in V:z[v]=info(T(v))
    for group,codes in [('poly',poly),('nonpoly',other),('poly_udhr',[c for c in poly if c not in G]),('all',list(refs)),('tablets',V)]:
        z[group]={'types':[min(z[c]['types'] for c in codes),max(z[c]['types'] for c in codes)]}
        for m in ['rep1','rep2',M[0]+'_shuffled',M[1]+'_adjacency_ratio',M[0]+'_adjacency_ratio']:
            z[group][m]=[min(z[c][m][1] for c in codes),max(z[c][m][1] for c in codes),max(z[c][m][2] for c in codes)]
    z['overlap_lag2']={v:[c for c in other if z[c]['rep2'][2]>=z[v]['rep2'][0]] for v in V}
    z['simple_minus_samoan']=q(series(T('simple'),'rep1')-series(S('smo'),'rep1'))
    return z

def block(path):
    b=read(path/'boundary.json')
    ch=read(path/'replicates-changed.json')
    seeds=b['config']['seeds']
    out={'path':path.name,'results':{},'changes':{},'max_move':[]}
    ff={a:[] for a in A}
    shifts=[]
    for i,n in enumerate(seeds):
        run=next(p for p in sorted(R.glob('*-repetition')) if read(p/'provenance.json')['config']['seed']==n)
        h=read(run/'repetition.json')
        base=read(run/'replicates.json')
        record={'baseline':run.name}
        for v in V:
            d=h['decisions'][v]
            h4=b['decisions']['original'][i][v]
            assert d['rule4']=={k:w for k,w in h4['rule4'].items() if k!='control_does_as_well'}
            assert all(d[k]==h4[k] for k in d if k!='rule4' and (n<3 or k!='K2'))
        assert all(h['summary'][k]==z for k,z in b['summary']['original'][i].items())
        if n<3: record['H4']=secondary(base,h)
        for a in A:
            raw=base|ch.get(f'{n}|{a}',{})
            summary=b['summary']['original'][i]|b['summary'][a][i]
            r,f=arm(raw,b['decisions'][a][i],summary)
            ff[a].append(f)
            record[a]=r
            if a in ('original','both'):
                for v in V:
                    lo,top,hi=r[v]['B5']
                    claim=b['B5'][a][v]
                    assert [lo[0],top.split('/')[1],hi[2],lo[0]>hi[2]]==[claim[k][i] for k in ('tablets_lo','top_ref','top_ref_hi','per_seed')]
                record[a]['mri_shuffle']=q(raw[S('mri_chant')]['shuffled'][M[0]])
            if a!='original':
                for k in ch[f'{n}|{a}']:
                    if not k.endswith('/syllable'):continue
                    for s in ['real','shuffled']:
                        for m in M:
                            a1,a2=q(base[k][s][m]),q(raw[k][s][m])
                            shifts.append([abs(a1[1]-a2[1]),n,k,s,m,a,a1,a2])
        out['results'][n]=record
    out['max_move']=max(shifts)
    for a in A[1:]:
        obj=b['verdicts'][a]['B3']
        assert len(ff[a][0])==obj['compared']==81
        changes={}
        for k in ff[a][0]:
            diff=[n for i,n in enumerate(seeds) if ff[a][i][k]!=ff['original'][i][k]]
            if diff:changes[k]=diff
            assert (len(diff)>=2)==(k in obj['changed'])
            assert (len(diff)==1)==(k in obj['seed_dependent'])
        out['changes'][a]=changes
        for v in V:
            for key in ('B1','B2'):
                fail=[n for n in seeds if (out['results'][n][a][v][key][2]<.5)!=(v!='simple')]
                assert (len(fail)>=2)==b['verdicts'][a][key][v]['withdrawn']
    out['robust']=not any(len(l)>=2 for l in out['changes']['both'].values())
    assert out['robust']==b['robust']
    return out
def margin(path):
    d=read(path/'k5_margin.json')
    a,b=[np.asarray(d[k]['per_seed'],int) for k in ('original','blank')]
    gap=b-a
    rs=np.random.default_rng(7)
    idx=rs.integers(0,len(a),(50000,len(a)))
    boot=lambda y:q(y[idx].mean(1))
    pooled={k:d[k]['pooled'] for k in ['original','blank']}
    assert all(all(x['ref_hi']>=x['tablets_lo'] for x in p.values())==d[k]['pooled_yes'] for k,p in pooled.items())
    return dict(path=path.name,counts=[int(sum(a)),int(sum(b))],gains=int(sum(gap>0)),losses=int(sum(gap<0)),
                diff=float(gap.mean()),bootstrap=[boot(a),boot(b),boot(gap)],pooled=pooled)
def sources():
    # Turn source blanks into unambiguously rejected rows using the old extraction.
    def sentinel(t):return '\n'.join(x if x.strip() else '99999' for x in t.splitlines())
    out={}
    files=sorted((g.ORE/'txt').glob('text-*-Quechua_Ore.txt'))
    texts=[p.read_text() for p in files]
    for code,f,fn in [('mri_chant',g.GREY/'kongamoteateamen00grey_djvu.txt',g.grey_lines),
                     ('haw_chant',g.EMERSON/'pg20299.txt',g.emerson_lines),
                     ('fin_chant',g.KALEVALA/'pg7000.txt',g.kalevala_lines),
                     ('quz_ritual',None,g.ore_lines)]:
        u=f.read_text() if f else texts
        probe=sentinel(u) if f else list(map(sentinel,u))
        assert fn(probe,True)==fn(u,True)
        assert ' '.join(fn(u)).split()==' '.join(fn(u,True)).split()
        lines=[g.load_genre(code,blank_breaks=b,fix_cleaning=c).lines for b,c in [(False,False),(True,False),(False,True),(True,True)]]
        flat=lambda ll:[w for l in ll for w in l]
        assert flat(lines[0])==flat(lines[1]) and flat(lines[2])==flat(lines[3])
        out[code]=[[len(l),len(flat(l)),sorted(sum(map(len,z)) for z in l)[len(l)//2],float(np.median([sum(map(len,z)) for z in l]))] for l in lines]
    # Hand transcription of the edits, against first-copy source line numbers.
    edits={'01':{16:'vnancha?chic',19:'tucu?nchic',33:'chaſquiſcan- (56) mantaca',66:'chaychay- (57) cunari',97:'gracia-\n(58) huan',100:'cam?aca'},
           '02':{55:'huchan(89)mantaracmi'},'03':{35:'yauyacha?cantam'},'07':{5:'Quichhua'},
           '08':{8:'quiſpi(249)chiſſunqui'},'09':{63:'huchay(260)quicuhacta',75:'p?chucaynioc',97:'cuti(261)ricuptijquica',157:'ñ?ſpa payman ſ?yacuy'},
           '10':{9:'pacha-llichinqui'},'L00':{12:'allcar?anquichu'},'L03':{14:'kuna-pi, fiesta-kuna-pi-pas llamca-q-chu'},'L05':{15:'ca?ochicuc'}}
    log=[]
    for file,text in zip(files,texts):
        key=file.name.split('-')[1]
        manual=[]
        for ln,word in sorted(edits.get(key,{}).items(),reverse=True):
            start=sum(map(len,text.splitlines(True)[:ln-1]))
            assert word in text[start:start+len(text.splitlines()[ln-1])+len(word)]
            for old in ([word] if ln!=157 else word.split()[::2]):
                new='' if key=='07' else re.sub(r'-\s*\(\d+\)\s*|\(\d+\)|[-?]','',old)
                norm=lambda s:' '.join(g.ore_normalise(w) for w in re.findall(r'[^\W\d_]+',s))
                manual.append((norm(old),norm(new)))
                log.append([key,ln,old,new,norm(old),norm(new)])
        for b in [False,True]:
            lines=g.ore_lines([text],b)
            for old,new in manual:
                match=re.compile(r'(?<!\S)'+re.escape(old)+r'(?!\S)')
                assert sum(len(match.findall(l)) for l in lines)==1,(key,old)
                lines=[match.sub(new,l).strip() for l in lines]
            assert list(filter(bool,lines))==g.ore_lines([text],b,True),(key,b)
    out['ore']={'files':len(files),'edits':log,'count':len(log),'tokens':[len(' '.join(g.ore_lines(texts,False,c)).split()) for c in [False,True]]}
    return out

def main():
    old=find('20261221-084210-*')
    replay,fresh=sorted(p for p in R.glob('*-repetition-boundary') if p!=old)
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    digest=sha(ROOT/'research/hypotheses/H4b-boundary-sensitivity.md')
    for p in (old,replay,fresh):
        assert read(p/'provenance.json')['config']['design_sha256']==digest
    hashes={}
    for name in ['boundary.json','replicates-changed.json','report.md']:
        assert (replay/name).read_bytes()==(old/name).read_bytes()
        hashes[name]=sha(replay/name)
    print('checking sources',flush=True)
    src=sources()
    print({k:v for k,v in src.items() if k!='ore'},flush=True)
    out=dict(design=digest,replay_sha256=hashes,sources=src,python=sys.executable,module=rongolab.__file__,
        margins=[margin(p) for p in sorted(R.glob('*-k5-margin'))],initial=block(replay),review=block(fresh))
    run=new_run('h4b-audit',dict(bootstrap_seed=7,paired_seed_resamples=50000,interval_order=['lo','median','hi'],task=7))
    save(run,'audit.json',out)
    shutil.copyfile(__file__,run/'h4b_audit.py')
    save(run,'report.md',"""# Independent H4b audit

See [review](../../research/reviews/2026-12-21-H4b-seeds345.md) and audit.json.
Test A distorted group LOLO 0.78 [0.61, 0.92], chance 0.33. This audit checks decisions, not language identity.
Intervals are 2.5th, 50th and 97.5th percentiles. K5 lists tablet then Kalevala intervals in rep1, rep2 order.
Margin bootstrap lists original, blank and blank minus original. Source arrays give lines, words, upper middle and conventional median, in original, blank, cleaning, both order.
To reproduce at the pinned commit, copy the six task 7 CLI outputs into results, place h4b_audit.py in rongolab/experiments and run python -m rongolab.experiments.h4b_audit.
""")
    print(run)
if __name__=='__main__': main()

