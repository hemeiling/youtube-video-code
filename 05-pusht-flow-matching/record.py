import sys, json, numpy as np, torch, subprocess, os
sys.argv_keep = sys.argv[:]; kind, H, width, tag, seeds = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], [int(x) for x in sys.argv[5].split(',')]
NOISE = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0; EDGE = int(sys.argv[7]) if len(sys.argv) > 7 else 0
sys.argv = ['exp.py', '--kind', kind, '--H', str(H), '--width', str(width), '--evalonly', tag, '--neval', '0', '--tag', 'rec_tmp']
src = open('exp.py').read().split("net.eval(); env =")[0]; exec(src)
net.eval(); import gymnasium as gym, gym_pusht
env = gym.make('gym_pusht/PushT-v0', obs_type='environment_state_agent_pos', render_mode='rgb_array', visualization_width=720, visualization_height=720); os.makedirs('rec', exist_ok=True)
for sd in seeds:
    if EDGE:
        r2 = np.random.RandomState(5000 + sd - 1000); side = r2.randint(4); u = r2.uniform(60, 452); v = r2.uniform(60, 95); bx, by = [(u, v), (u, 512 - v), (v, u), (512 - v, u)][side]
        o, _ = env.reset(seed=sd, options={'reset_to_state': [r2.uniform(50, 450), r2.uniform(50, 450), bx, by, r2.uniform(-np.pi, np.pi)]})
    else: o, _ = env.reset(seed=sd)
    rng = np.random.RandomState(123 + sd); frames = [env.render()]; pos = [o['agent_pos'].copy()]; covs = []
    vec = lambda o: np.concatenate([o['environment_state'], o['agent_pos']]).astype(np.float32) + (rng.randn(18).astype(np.float32) * NOISE if NOISE else 0); prev = vec(o); done = False; q = []
    while not done:
        cur = vec(o)
        if not q: q = list((net.act(torch.tensor(norm_o(np.concatenate([prev, cur])))[None])[0].reshape(H, 2).numpy()[:EX] + 1.0) * 256.0)
        prev = cur; o, r, te, tru, info = env.step(np.clip(q.pop(0), 0, 512)); frames.append(env.render()); pos.append(o['agent_pos'].copy()); covs.append(info['coverage']); done = te or tru
    P = np.array(pos); step = np.linalg.norm(np.diff(P, axis=0), axis=1); out = f'rec/{tag}_seed{sd}' + (f'_n{int(NOISE)}' if NOISE else '') + ('_edge' if EDGE else '') + '.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '720x720', '-r', '10', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(np.ascontiguousarray(f[:, :, :3]).tobytes())
    p.stdin.close(); p.wait()
    last = step[-50:]; print(json.dumps({'tag': tag, 'seed': sd, 'steps': len(step), 'success': bool(info['is_success']), 'max_cov': round(max(covs), 2), 'final_cov': round(covs[-1], 2), 'path_px': round(float(step.sum())), 'mean_step_px': round(float(step.mean()), 1), 'still_frac_last50': round(float((last < 1.0).mean()), 2), 'still_frac_all': round(float((step < 1.0).mean()), 2), 'cov_at_100': round(covs[min(99, len(covs)-1)], 2)}))
