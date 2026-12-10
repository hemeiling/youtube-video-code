"""Push-T imitation experiments on CPU. Usage:
python3 exp.py --kind mse|flow --H 16 --ex 8 --steps 20000 --seed 0 --tag name [--neval 50]
Data: lerobot/pusht_keypoints (206 human demos). Sim: gym-pusht."""
import argparse, json, time, glob, os, numpy as np, torch, torch.nn as nn, pyarrow.parquet as pq
import gymnasium as gym, gym_pusht
p = argparse.ArgumentParser()
for a, d in (('--kind', 'mse'), ('--tag', 'run')): p.add_argument(a, default=d)
for a, d in (('--H', 1), ('--ex', 0), ('--steps', 20000), ('--seed', 0), ('--neval', 50), ('--width', 512), ('--fsteps', 10)): p.add_argument(a, type=int, default=d)
p.add_argument('--noise', type=float, default=0.0)      # eval: sensor noise (pixels, std)
p.add_argument('--edge', type=int, default=0)           # eval: start the block near the edge of the table
p.add_argument('--evalonly', default='')
p.add_argument('--threads', type=int, default=1); p.add_argument('--budget', type=int, default=0); p.add_argument('--ema', type=float, default=0.0); p.add_argument('--lr', type=float, default=1e-3)
g = p.parse_args(); torch.set_num_threads(g.threads); H = g.H; EX = g.ex or max(1, H // 2)
torch.manual_seed(g.seed); np.random.seed(g.seed)
NOBS = 2; OD = 18 * NOBS

class Net(nn.Module):
    def __init__(s, kind):
        super().__init__(); s.kind = kind; ind = OD + (2 * H + 16 if kind == 'flow' else 0); w = g.width
        s.f = nn.Sequential(nn.Linear(ind, w), nn.SiLU(), nn.Linear(w, w), nn.SiLU(), nn.Linear(w, w), nn.SiLU(), nn.Linear(w, w), nn.SiLU(), nn.Linear(w, 2 * H))
    def temb(s, t): 
        k = torch.arange(8) ; return torch.cat([torch.sin(t * (2.0 ** k) * 3.14159), torch.cos(t * (2.0 ** k) * 3.14159)], -1)
    def forward(s, o, a=None, t=None):
        return s.f(o) if s.kind == 'mse' else s.f(torch.cat([o, a, s.temb(t)], -1))
    @torch.no_grad()
    def act(s, o):
        if s.kind == 'mse': return s.f(o)
        a = torch.randn(o.shape[0], 2 * H)
        for k in range(g.fsteps):
            t = torch.full((o.shape[0], 1), k / g.fsteps); a = a + s.forward(o, a, t) / g.fsteps
        return a

def norm_o(x): return x / 256.0 - 1.0
def load():
    t = pq.read_table(glob.glob('data_kp/data/chunk-000/*.parquet')[0]).to_pydict()
    S = np.concatenate([np.array(t['observation.environment_state'], np.float32), np.array(t['observation.state'], np.float32)], 1)
    A = np.array(t['action'], np.float32); ep = np.array(t['episode_index']); X = []; Y = []
    for e in np.unique(ep):
        ii = np.where(ep == e)[0]
        for k, i in enumerate(ii):
            X.append(np.concatenate([S[ii[max(k - 1, 0)]], S[i]])); Y.append(A[[ii[min(k + j, len(ii) - 1)] for j in range(H)]].reshape(-1))
    return torch.tensor(norm_o(np.stack(X))), torch.tensor(norm_o(np.stack(Y)))

import copy
net = Net(g.kind); ck = f'ck/{g.evalonly or g.tag}.pt'; os.makedirs('ck', exist_ok=True); tr = 0; loss = torch.tensor(0.); st = f'ck/{g.tag}.state'
if g.evalonly: net.load_state_dict(torch.load(ck))
else:
    X, Y = load(); opt = torch.optim.AdamW(net.parameters(), g.lr, weight_decay=1e-6); ema = copy.deepcopy(net); s0 = 0; spent = 0
    if os.path.exists(st):
        d = torch.load(st, weights_only=False); net.load_state_dict(d['net']); ema.load_state_dict(d['ema']); opt.load_state_dict(d['opt']); s0 = d['step']; spent = d['spent']
    t0 = time.time(); s = s0
    while s < g.steps and not (g.budget and time.time() - t0 > g.budget):
        for q in opt.param_groups: q['lr'] = float(g.lr * 0.5 * (1 + np.cos(np.pi * s / g.steps)) * min(1.0, (s + 1) / 500))
        b = torch.randint(0, len(X), (256,)); o = X[b]; a = Y[b]
        if g.kind == 'mse': loss = ((net(o) - a) ** 2).mean()
        else:
            e = torch.randn_like(a); t = torch.rand(len(b), 1); at = t * a + (1 - t) * e; loss = ((net(o, at, t) - (a - e)) ** 2).mean()
        opt.zero_grad(); loss.backward(); opt.step(); s += 1
        if g.ema:
            with torch.no_grad():
                for pe, pn in zip(ema.parameters(), net.parameters()): pe.mul_(g.ema).add_(pn.detach(), alpha=1 - g.ema)
    tr = spent + time.time() - t0
    torch.save({'net': net.state_dict(), 'ema': ema.state_dict(), 'opt': opt.state_dict(), 'step': s, 'spent': tr}, st)
    if s < g.steps: print(json.dumps({'tag': g.tag, 'partial_step': s, 'of': g.steps, 'loss': round(float(loss.detach()), 5)})); raise SystemExit
    if g.ema: net = ema
    torch.save(net.state_dict(), ck)
net.eval(); env = gym.make('gym_pusht/PushT-v0', obs_type='environment_state_agent_pos'); cov = []; suc = []; rng = np.random.RandomState(123)
for e in range(g.neval):
    if g.edge:
        r2 = np.random.RandomState(5000 + e); side = r2.randint(4); u = r2.uniform(60, 452); v = r2.uniform(60, 95)
        bx, by = [(u, v), (u, 512 - v), (v, u), (512 - v, u)][side]
        o, _ = env.reset(seed=1000 + e, options={'reset_to_state': [r2.uniform(50, 450), r2.uniform(50, 450), bx, by, r2.uniform(-np.pi, np.pi)]})
    else: o, _ = env.reset(seed=1000 + e)
    def vec(o):
        x = np.concatenate([o['environment_state'], o['agent_pos']]).astype(np.float32)
        return x + rng.randn(18).astype(np.float32) * g.noise if g.noise else x
    prev = vec(o); done = False; best = 0; q = []
    while not done:
        cur = vec(o)
        if not q:
            a = net.act(torch.tensor(norm_o(np.concatenate([prev, cur])))[None])[0].reshape(H, 2).numpy(); q = list((a[:EX] + 1.0) * 256.0)
        prev = cur; o, r, te, tru, info = env.step(np.clip(q.pop(0), 0, 512)); best = max(best, info['coverage']); done = te or tru
    cov.append(best); suc.append(int(info['is_success']))
res = {'tag': g.tag, 'kind': g.kind, 'H': H, 'exec': EX, 'steps': g.steps, 'seed': g.seed, 'noise': g.noise, 'edge': g.edge, 'train_s': round(tr), 'loss': round(float(loss.detach()), 5),
       'success': round(float(np.mean(suc)), 3), 'coverage': round(float(np.mean(cov)), 3), 'cov_se': round(float(np.std(cov) / np.sqrt(len(cov))), 3), 'n_eval': g.neval, 'params': sum(q.numel() for q in net.parameters())}
print(json.dumps(res)); open('results.jsonl', 'a').write(json.dumps(res) + '\n')
