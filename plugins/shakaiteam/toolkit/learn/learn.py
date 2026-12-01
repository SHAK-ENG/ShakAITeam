#!/usr/bin/env python3
"""ShakAITeam learner — a contextual multi-armed bandit over the team's own decisions.

Every finished task is one training episode. Reward = quality − cost penalty:
    quality = 0.6·rating_value + 0.4·(score/20 if scored else rating_value)
              rating_value: numeric 1–5 from the feedback form → (n−1)/4  (old words: good=4, fixes=3, redo=1);
              pending/skipped → episode not used yet
    cost    = cost_units / median cost_units of that task type   (1.0 = typical)
    reward  = quality − LAMBDA·log2(cost)   (cheaper than typical earns a bonus, pricier a penalty; LAMBDA 0.15)
Each decision made in a task (ledger/decisions.csv: task_id,dimension,context,choice) gets that task's reward.
Value per (dimension, context, choice) = running mean, switching to an exponential moving average (ALPHA) after 1/ALPHA tries, so old results fade.
Recommendation = argmax UCB: value + C·sqrt(ln N / n). Arms tried < MIN_TRIES get explored first, unless at least half of
their (2+) episodes were rated ≤2 / 5 (then they're banned for that context). This keeps exploring cheaper options while
exploiting what has worked.

Dimensions written by /shak:  team (context = task_type/polish), model (context = role/task_type),
technique (context = entity), recipe (context = task_type, choice = recipe version), level (context = task_type).

Usage: python3 -I learn.py <team_data_dir>      → writes <dir>/policy.json and <dir>/policy.md, prints a summary
       python3 -I learn.py --selftest
"""
import csv, json, math, os, sys, statistics
from collections import defaultdict

ALPHA, C, MIN_TRIES, LAMBDA = 0.35, 0.25, 2, 0.15
WORDS = {'good': 4, 'fixes': 3, 'redo': 1}

def rating_value(raw):
    """1–5 (int/float/'4/5') or legacy word → 0..1, or None if unrated."""
    s = (raw or '').strip().lower().split('/')[0]
    if s in WORDS: n = WORDS[s]
    else:
        try: n = float(s)
        except ValueError: return None
    return None if not 1 <= n <= 5 else (n - 1) / 4

def read_csv(p):
    if not os.path.exists(p): return []
    with open(p, newline='') as f: return list(csv.DictReader(f))

def rewards(tasks):
    med = defaultdict(list)
    for t in tasks:
        try: med[t['task_type']].append(float(t.get('cost_units') or 0))
        except ValueError: pass
    med = {k: (statistics.median(v) or 1) for k, v in med.items() if v}
    out = {}
    for t in tasks:
        r = rating_value(t.get('rating'))
        if r is None: continue
        try: score = float(t.get('score') or '')
        except ValueError: score = None
        q = 0.6*r + 0.4*(score/20 if score is not None else r)
        try: cost = float(t.get('cost_units') or 0) / med.get(t['task_type'], 1)
        except (ValueError, ZeroDivisionError): cost = 1
        out[t['task_id']] = {'reward': round(q - LAMBDA*math.log2(max(cost, 0.05)), 4), 'low': r <= 0.25,
                             'date': t.get('date', ''), 'type': t['task_type'], 'quality': round(q, 3), 'cost_x': round(cost, 2)}
    return out

def learn(data_dir):
    tasks = read_csv(f'{data_dir}/ledger/tasks.csv'); dec = read_csv(f'{data_dir}/ledger/decisions.csv')
    R = rewards(tasks)
    order = {t['task_id']: i for i, t in enumerate(tasks)}
    dec.sort(key=lambda d: order.get(d['task_id'], 1e9))
    arms = defaultdict(lambda: {'value': None, 'n': 0, 'redo': 0, 'last': ''})
    for d in dec:
        if d['task_id'] not in R: continue
        e = R[d['task_id']]; a = arms[(d['dimension'], d['context'], d['choice'])]
        a['n'] += 1; step = max(1/a['n'], ALPHA)
        a['value'] = e['reward'] if a['value'] is None else (1-step)*a['value'] + step*e['reward']
        a['redo'] += e['low']; a['last'] = e['date']
    ctx = defaultdict(list)
    for (dim, c, ch), a in arms.items(): ctx[(dim, c)].append((ch, a))
    policy = {}
    for (dim, c), lst in sorted(ctx.items()):
        N = sum(a['n'] for _, a in lst) or 1; ranked = []
        for ch, a in lst:
            if a['n'] >= 2 and a['redo']/a['n'] >= 0.5: ucb, status = -9, 'banned'
            elif a['n'] < MIN_TRIES: ucb, status = 9 + (a['value'] or 0), 'explore'
            else: ucb, status = a['value'] + C*math.sqrt(math.log(N)/a['n']), 'proven'
            ranked.append({'choice': ch, 'value': round(a['value'], 3), 'n': a['n'], 'ucb': round(ucb, 3), 'status': status, 'last': a['last']})
        ranked.sort(key=lambda x: -x['ucb'])
        best_proven = max((r for r in ranked if r['status'] == 'proven'), key=lambda r: r['value'], default=None)
        policy.setdefault(dim, {})[c] = {'recommend': ranked[0]['choice'], 'best_proven': best_proven and best_proven['choice'], 'arms': ranked}
    # learning curve: mean reward of first vs second half per task type
    curve = {}
    by = defaultdict(list)
    for tid in sorted(R, key=lambda k: order.get(k, 0)): by[R[tid]['type']].append(R[tid]['reward'])
    for k, v in by.items():
        h = len(v)//2
        curve[k] = {'episodes': len(v), 'first_half': round(statistics.mean(v[:h]), 3) if h else None,
                    'second_half': round(statistics.mean(v[h:]), 3), 'last': v[-1]}
    out = {'params': {'alpha': ALPHA, 'c': C, 'min_tries': MIN_TRIES, 'lambda': LAMBDA}, 'episodes': len(R),
           'learning_curve': curve, 'policy': policy}
    json.dump(out, open(f'{data_dir}/policy.json', 'w'), indent=1)
    lines = ['# Learned policy (auto-generated by toolkit/learn/learn.py — do not hand-edit)', '',
             f'Episodes with feedback: {len(R)}', '', '## Learning curve (mean reward, ↑ = improving)', '',
             '| task type | episodes | first half | second half | last |', '|---|---|---|---|---|']
    for k, v in curve.items(): lines.append(f"| {k} | {v['episodes']} | {v['first_half']} | {v['second_half']} | {v['last']} |")
    lines += ['', '## Recommendations', '', '| dimension | context | recommend | best proven | arms (value·n·status) |', '|---|---|---|---|---|']
    for dim, cs in policy.items():
        for c, p in cs.items():
            arms_s = '; '.join(f"{a['choice']} ({a['value']}·{a['n']}·{a['status']})" for a in p['arms'][:4])
            lines.append(f"| {dim} | {c} | {p['recommend']} | {p['best_proven'] or '—'} | {arms_s} |")
    open(f'{data_dir}/policy.md', 'w').write('\n'.join(lines) + '\n')
    return out

def sim(seed):
    import tempfile, random
    random.seed(seed); d = tempfile.mkdtemp(); os.makedirs(f'{d}/ledger')
    true_q = {'cheap': 0.9, 'standard': 0.8, 'strong': 0.85}; cost = {'cheap': 300, 'standard': 1000, 'strong': 3000}
    T = [['task_id','date','entity','task_type','complexity','polish','team','questions_asked','agent_tokens','cost_units','baseline_units','saved_pct','revisions','escalations','rating','score']]
    D = [['task_id','dimension','context','choice']]
    for i in range(40):
        os.environ.pop('X', None)
        pol = learn(d) if i >= 3 else None
        ch = (pol['policy'].get('team', {}).get('bug-fix/balanced', {}) or {}).get('recommend') if pol else ['cheap','standard','strong'][i]
        ch = ch or 'standard'
        good = random.random() < true_q[ch]; rating = random.choice(['4', '5']) if good else random.choice(['1', '2', '3'])
        T.append([f't{i}', '2026-12-01', 'x', 'bug-fix', 'C2', 'balanced', ch, 0, 0, cost[ch], 0, 0, 0, 0, rating, ''])
        D.append([f't{i}', 'team', 'bug-fix/balanced', ch])
        for f, rows in (('tasks', T), ('decisions', D)):
            with open(f'{d}/ledger/{f}.csv', 'w', newline='') as fh: csv.writer(fh).writerows(rows)
    p = learn(d); return p['policy']['team']['bug-fix/balanced']['best_proven'], [r[6] for r in T[1:]]

def selftest():
    # Simulated world: 'cheap' team succeeds 90% at 0.3x cost, 'standard' 80% at 1x, 'strong' 85% at 3x.
    # A good learner should settle on 'cheap' in most runs.
    res = [sim(s) for s in range(1, 11)]
    wins = sum(r == 'cheap' for r, _ in res)
    print('selftest: cheap found best in', wins, '/ 10 runs; last-10 picks of run 1:', res[0][1][-10:])
    assert wins >= 8, 'learner should discover the cheap team is as good and cheaper'
    print('SELFTEST PASS')


if __name__ == '__main__':
    if '--selftest' in sys.argv: selftest()
    else:
        o = learn(sys.argv[1]); print(f"episodes={o['episodes']} dims={list(o['policy'])}"); print(open(f'{sys.argv[1]}/policy.md').read()[:1500])
