# Dip & Grind Rider — btc-race-24h-20261201-1800

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/rungkad1111/btc-race-24h-20261201-1800/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/rungkad1111/btc-race-24h-20261201-1800/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

A long-only cbBTC trading bot for make.fun's "Race a BTC trading bot live
for 24 hours" (competition `btc-race-24h-20261201-1800`), written in Python
3.13 with the standard library only.

## How to run

```sh
python3 -P -s main.py
```

The bot speaks `agent-fun/bars-replay/v1` on stdin/stdout (one JSON line
per minute bar, one reply per batch) through the vendored shim
`vendor/makefun_bars.py`, copied unchanged from the competition kit.

## Strategy in one paragraph

Two ways in, one way out. The bot buys the whole cash when the 120-minute
return falls to −70 bps or worse (a washout dip), or when the 60-minute
return reaches +60 bps while the 240-minute return is not negative (a
grind already running). Every position exits on a trailing stop of 200 bps
from the highest close seen while holding — there is no take-profit
target, so a position rides until the market gives back 2% from its
peak. After any exit the bot waits 60 bars before entering again. If
nothing has ever been bought by bar 1320, it buys once with a 60 bps
trailing stop so the entry always clears the one-trade guardrail. No
entry after bar 1379. See `STRATEGY.md` for the full reasoning, the
numbers behind every threshold, and what was tried and rejected.

## Local results (kit grade-local, driver process, Python 3.13.18)

Dev window (30 Nov 18:00Z – 1 Dec 18:00Z, 1,440 bars):

| metric | value |
| --- | --- |
| net PnL | **+$36.52** |
| trades | 1 |
| max drawdown | 1.94% |
| fees | $0.81 |
| PnL at 2x fees | +$35.70 (grade-local) |

The dev gate needs net PnL above $0; this entry clears it with room.
Out-of-sample windows (same code, no re-tuning): 28–29 Nov washout
window +$12.24, 22–23 Nov uptrend window +$21.00, overlapping 30 Nov –
1 Dec window +$31.61. Worst of the four windows: +$12.24. Two
grade-local runs give identical `action_log_sha256` (deterministic).

House baselines on the same dev window for comparison: momentum +$29.67,
buy-and-hold +$25.26, ema-cross −$107.37, rsi-bollinger −$14.90,
adx-momentum −$40.00, hold-cash $0.00.

## Files

- `main.py` — the bot (stdlib only; integer basis-point math, no floats,
  no clock, no randomness, no environment, no files).
- `vendor/makefun_bars.py` — the kit's Python protocol shim, copied
  byte for byte from the kit's `sdk/makefun_bars.py`.
- `STRATEGY.md` — design, tuning evidence, rejected variants.
- `LICENSE` — MIT.
- `.makefun/owner.json` — claim file naming the entrant's linked wallet.

<sub>Entered on [make.fun](https://make.fun/?ref=bpba5ngb&utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
