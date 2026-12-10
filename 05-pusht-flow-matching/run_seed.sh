#!/bin/sh
# full set for one seed; resumable (re-run the same line to continue)
S=$1; cd "$(dirname "$0")"
done_tag() { grep -q "\"tag\": \"$1\", \"kind\"" results.jsonl 2>/dev/null; }
done_tag mse_h1_s$S       || python3 exp.py --kind mse  --H 1  --steps 20000 --seed $S --tag mse_h1_s$S
done_tag mse_h16_big_s$S  || python3 exp.py --kind mse  --H 16 --steps 60000 --ema 0.999 --width 768 --seed $S --tag mse_h16_big_s$S
done_tag flow_h16_big_s$S || python3 exp.py --kind flow --H 16 --steps 60000 --ema 0.999 --width 768 --seed $S --tag flow_h16_big_s$S
for N in 5 10; do done_tag flow_noise${N}_s$S || python3 exp.py --kind flow --H 16 --width 768 --seed $S --evalonly flow_h16_big_s$S --noise $N --tag flow_noise${N}_s$S; done
done_tag flow_edge_s$S || python3 exp.py --kind flow --H 16 --width 768 --seed $S --evalonly flow_h16_big_s$S --edge 1 --tag flow_edge_s$S
echo ALLDONE $S
