"""Statistical audit of transcribed tables (see AUDIT_PROTOCOL.md).
Reads audit/raw/rec*.json, writes audit/out/checks_long.csv (one row per check instance)
and audit/out/study_summary.csv (one row per report)."""
import json, glob, re, math, os
import numpy as np, pandas as pd
from scipy import stats

TOL = 0.02
import sys
RAW = sys.argv[1] if len(sys.argv) > 1 else 'raw'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), sys.argv[2] if len(sys.argv) > 2 else 'out'); os.makedirs(OUT, exist_ok=True)

def num(s):
    """Parse a printed number; return (value, decimals) or (None, None)."""
    if s is None: return None, None
    s = str(s).strip().replace('−', '-').replace('–', '-').replace(',', '.')
    s = re.sub(r'[*†a-zA-Z\s]+$', '', s)
    if re.fullmatch(r'[-+]?0\d+', s): return None, None  # printed typo such as "089"
    m = re.fullmatch(r'[-+]?(\d*\.?\d+)', s)
    if not m: return None, None
    d = len(s.split('.')[1]) if '.' in s else 0
    return float(s), d

def parse_p(s):
    """Return (kind, value): kind in '=','<','>' or 'stars'."""
    if s is None: return None
    t = str(s).strip().replace(' ', '').replace('−', '-')
    if re.fullmatch(r'\*+', t): return ('stars', len(t))
    t = t.lower().replace('p', '')
    m = re.fullmatch(r'([<>=≤]?)(0?\.\d+|0|1(\.0+)?)', t)
    if not m: return None
    op = {'≤': '<', '': '='}.get(m.group(1), m.group(1))
    return (op, float(m.group(2)))

def p_from_t(t, df=None):
    return 2 * stats.norm.sf(abs(t)) if not df or df > 1000 else 2 * stats.t.sf(abs(t), df)

def p_consistent(tstr, pstr, n):
    t, dt = num(tstr); P = parse_p(pstr)
    if t is None or P is None: return None
    # range of t consistent with rounding
    h = 0.5 * 10 ** (-dt) if dt else 0.5
    lo, hi = max(abs(t) - h, 0), abs(t) + h
    dfs = [None, 30] + ([n - 1] if n and n > 31 else [])
    ps = [p_from_t(x, d) for x in (lo, hi) for d in dfs]
    pmin, pmax = min(ps), max(ps)
    kind, v = P
    if kind == 'stars':
        thr = {1: .05, 2: .01, 3: .001}.get(v, .001)
        ok = pmin < thr
        gross = not (pmin < .05)
        return ok, gross, pmin, pmax
    if kind == '<':
        ok = pmin < v + 1e-12
        gross = (v <= .05) and not (pmin < .05)
    elif kind == '>':
        ok = pmax > v - 1e-12
        gross = (v >= .05) and (pmax < .05)
    else:
        dp = len(str(v).split('.')[1]) if '.' in str(v) else 3
        hp = 0.5 * 10 ** (-dp)
        ok = (pmin <= v + hp + 1e-12) and (pmax >= v - hp - 1e-12) or (v == 0 and pmin < 10 ** (-dp))
        gross = ((v < .05) != (pmin < .05)) and ((v < .05) != (pmax < .05))
    return ok, (not ok) and gross, pmin, pmax

def cr_ave(loads):
    l = np.array(loads)
    cr = l.sum() ** 2 / (l.sum() ** 2 + (1 - l ** 2).sum())
    return cr, (l ** 2).mean()

def matrix(block):
    if not block or not block.get('matrix'): return None, None
    labels = block.get('labels') or []
    M = block['matrix']; k = len(M)
    A = np.full((k, k), np.nan)
    for i, row in enumerate(M):
        for j, c in enumerate(row[:k]):
            v, _ = num(c)
            if v is not None: A[i, j] = v
    return labels, A

def symmetrize(A):
    B = A.copy()
    for i in range(len(B)):
        for j in range(len(B)):
            if np.isnan(B[i, j]) and not np.isnan(B[j, i]): B[i, j] = B[j, i]
    return B

rows, summ = [], []
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), RAW, 'rec*.json'))):
    d = json.load(open(f)); rec = str(d.get('rec'))
    if d.get('status') == 'blocked':
        summ.append(dict(rec=rec, status='blocked')); continue
    for s in d.get('samples', []):
        lab = s.get('label', 'S1')
        def add(check, ok, detail='', gross=False, checkable=True):
            rows.append(dict(rec=rec, sample=lab, check=check, checkable=checkable,
                             inconsistent=(None if not checkable else (not ok)), gross=bool(gross), detail=detail))
        cons = s.get('constructs') or []
        ns = [num(x.get('value'))[0] for x in s.get('n_statements') or []]
        ns = [int(x) for x in ns if x]
        N = max(set(ns), key=ns.count) if ns else None
        # availability
        add('A1_correlations', bool((s.get('correlations') or {}).get('matrix')) or bool((s.get('fornell_larcker') or {}).get('matrix')))
        add('A2_reliability', bool(cons) and all(c.get('alpha') or c.get('cr') or c.get('rho_a') for c in cons))
        add('A3_loadings', bool(cons) and any(any(i.get('loading') for i in c.get('items') or []) for c in cons))
        add('A4_items', bool(s.get('items_reported')))
        add('A5_N', bool(ns))
        paths = s.get('paths') or []
        add('A6_inference', bool(paths) and all(p.get('t') or p.get('se') or p.get('p') or p.get('ci') for p in paths))
        add('A7_cmb', bool(s.get('cmb_assessed')))
        # C7 N consistency
        add('C7_N', len(set(ns)) <= 1, detail=str(sorted(set(ns))), checkable=len(ns) >= 2)
        # C1/C2/C9 per construct
        for c in cons:
            L = [num(i.get('loading'))[0] for i in c.get('items') or []]
            L = [x for x in L if x is not None]
            for key in ('alpha', 'cr', 'rho_a', 'ave'):
                v, _ = num(c.get(key))
                if v is not None and not (0 <= v <= 1):
                    add('C9_impossible', False, f"{c.get('name')} {key}={c.get(key)}")
            for x in L:
                if abs(x) > 1: add('C9_impossible', False, f"{c.get('name')} loading={x}")
            if len(L) >= 2 and all(0 < x <= 1 for x in L):
                crr, aver = cr_ave(L)
                v, _ = num(c.get('cr'))
                if v is not None:
                    add('C1_CR', abs(v - crr) <= TOL, f"{c.get('name')}: reported {v}, recomputed {crr:.3f}")
                v, _ = num(c.get('ave'))
                if v is not None:
                    add('C2_AVE', abs(v - aver) <= TOL, f"{c.get('name')}: reported {v}, recomputed {aver:.3f}")
        # C3 p vs t
        for p in paths:
            r = p_consistent(p.get('t'), p.get('p'), N)
            if r is None: continue
            ok, gross, pmin, pmax = r
            add('C3_p_t', ok, f"{p.get('path')}: t={p.get('t')}, p={p.get('p')}, p from t in [{pmin:.4g},{pmax:.4g}]", gross=gross)
        # C4 correlation admissibility; C9 |r|>1
        for key in ('correlations', 'fornell_larcker'):
            labs, A = matrix(s.get(key))
            if A is None: continue
            k = len(A); R = symmetrize(A)
            off = [R[i, j] for i in range(k) for j in range(k) if i != j and not np.isnan(R[i, j])]
            if any(abs(x) > 1 for x in off): add('C9_impossible', False, f'{key}: |r|>1')
            if key == 'correlations' or (s.get('fornell_larcker') or {}).get('diag_is') in ('sqrtAVE', 'AVE'):
                C = R.copy(); np.fill_diagonal(C, 1.0)
                if not np.isnan(C).any() and k >= 3:
                    ev = np.linalg.eigvalsh(C).min()
                    add('C4_PSD', ev >= -0.001, f'{key}: min eigenvalue {ev:.4f}')
        # C5 Fornell-Larcker
        fl = s.get('fornell_larcker') or {}
        labs, A = matrix(fl)
        if A is not None and fl.get('diag_is') in ('sqrtAVE', 'AVE'):
            R = symmetrize(A); k = len(R)
            diag = np.diag(R).copy()
            if fl['diag_is'] == 'AVE': diag = np.sqrt(diag)
            viol = [(labs[i] if i < len(labs) else i, labs[j] if j < len(labs) else j)
                    for i in range(k) for j in range(k) if i != j and not np.isnan(R[i, j]) and abs(R[i, j]) > min(diag[i], diag[j]) + 1e-9]
            claim = (fl.get('claim') or '').lower()
            claimed = bool(claim) and not re.search(r'not (met|establish|satisf)|violat|fail', claim)
            add('C5_FL', not (viol and claimed), f'violations {viol[:4]} claim="{fl.get("claim")}"', checkable=claimed)
            # cross-check reported AVE vs diagonal
        # C6 HTMT
        ht = s.get('htmt') or {}
        labs, A = matrix(ht)
        if A is not None:
            vals = [x for x in A.flatten() if not np.isnan(x) and x != 1.0]
            over1 = [x for x in vals if x > 1]
            claim = (ht.get('claim') or '').lower()
            claimed = bool(claim) and not re.search(r'not (met|establish|satisf)|violat|fail|except', claim)
            add('C6_HTMT', not over1 and not (claimed and any(x >= .90 for x in vals)),
                f'max HTMT {max(vals) if vals else None}; claim="{ht.get("claim")}"')
long = pd.DataFrame(rows)
long.to_csv(os.path.join(OUT, 'checks_long.csv'), index=False)
if len(long):
    s = (long[long.checkable].groupby(['rec', 'check']).inconsistent.max().unstack())
    s.to_csv(os.path.join(OUT, 'study_summary.csv'))
    print(long[long.checkable].groupby('check').inconsistent.agg(['count', 'mean']))
