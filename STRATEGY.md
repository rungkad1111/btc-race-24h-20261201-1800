# STRATEGY.md — Dip & Grind Rider

Competition: `btc-race-24h-20261201-1800` — race a BTC bot live for 24h.
Rank key: net PnL on the race window only. Dev gate: latest dev grade
must be net PnL > $0. Guardrails on the race window: ≥ 1 filled trade
and max drawdown ≤ 25%. Tie-break: smaller max drawdown, then earlier
receipt. A full-size round trip costs ~33 bps on this window's depth
(4+4 fee, 2+2 slippage, ~10 bps impact per side at ~$958k median depth),
so a trade must catch a move clearly larger than that.

## The dev window (30 Nov 18:00Z – 1 Dec 18:00Z)

$58,778 → $60,463 (+286 bps), range $57,832–$61,400 (617 bps), 145 flat
bars, median |1-minute return| 3 bps. Shape: an early dip in hours 0–1
to $57,832 (−180 bps from the open), then a long grind up to a $61,400
peak at bar 1029, a −140 bps pullback in hour 19, a partial recovery,
and a drift down into the close. This window rewards buying the early
dip and riding — buy-and-hold makes +$25.26 and momentum +$29.67 — and
punishes late dip-buying: the hour-19 pullback is a top, not a bottom.

## The rules

All decisions use integer basis points on closes; fills land at the next
bar's open, so every signal is evaluated on the close just received.

1. **Dip leg.** Flat and the 120-minute return ≤ −70 bps → buy all cash.
   120 minutes is short enough to catch the early dip (the 240-minute
   return does not see it until the recovery is already underway) and
   long enough not to fire on one-minute noise.
2. **Trend leg.** Flat and the 60-minute return ≥ +60 bps while the
   240-minute return ≥ 0 → buy all cash. This is the leg that earns in
   a steady uptrend with no washout: on the 22–23 Nov window it is the
   only entry and makes +$21.00. The 240-minute gate keeps it out of
   choppy, directionless markets (a +40 bps trigger without the gate
   loses money on the washout window).
3. **Exit.** While holding, track the highest close since entry. Sell
   everything when the close falls 200 bps below that peak. No
   take-profit: a +200 bps target exits the grind far too early (the
   dev window's dip-to-peak move is +600 bps). The trailing stop is the
   whole exit.
4. **Cooldown.** After any exit, no entry for 60 bars. The bot never
   re-buys the same falling knife in the same hour; in a synthetic
   −400 bps crash this saves ~$12 versus immediate re-entry.
5. **Fallback.** If no buy has ever been decided by bar 1320, buy once
   with a 60 bps trailing stop. This only ever fires on a window with
   no signal at all; on a perfectly flat synthetic window it costs
   −$3.31, the price of always clearing the one-trade guardrail.
6. **No entry after bar 1379**, so a position opened at the very end
   cannot be flattened into a closing crash. Max slippage 500 bps on
   every order (one-minute moves in the data are far below it).

## What the numbers say

Local simulator (exact replica of the kit's fill math, validated to the
cent against grade-local on buy-and-hold, momentum and hold-cash):

| window | PnL | trades | max DD |
| --- | --- | --- | --- |
| dev (30 Nov–1 Dec) | +$36.52 | 1 | 1.94% |
| washout (28–29 Nov) | +$12.24 | 2 | 2.20% |
| uptrend (22–23 Nov) | +$21.00 | 1 | 1.98% |
| overlapping (30 Nov–1 Dec) | +$31.61 | 3 | 2.78% |
| synthetic flat | −$3.31 | 1 | 0.33% |
| synthetic −300 bps drift | −$5.82 | 1 | 0.58% |
| synthetic −400 bps crash | −$28.05 | 3 | 2.81% |
| synthetic +300 bps drift | −$0.92 | 1 | 0.17% |

Worst of the four real windows: +$12.24. The dev trade: buy bar 121
at ~$58,205 (the early dip), ride the whole grind, flatten at the close
~$60,379. The washout trade: buy bar 635 at ~$58,777, trail out bar
1423 at ~$59,544. The uptrend trade: trend leg buys bar 241 at
~$59,719 and rides to the flatten.

Neighbourhood (plateau, not a spike): dip thresholds −60/−70/−80 bps
all give worst-window +$12.24; trail 180/190/200 bps all give
worst-window +$12.24 to +$13.88; trend triggers +55/+60/+65 bps are
identical on every window. The submitted values sit in the middle of
these plateaus.

## Tried and rejected

- **The previous race's parameters unchanged** (240-minute dip ≤ −70,
  TP +200 / trail 80, deep tier −150 / TP +400 / trail 150): **−$26.89
  on this dev window, 9 trades** — it fires on the hour-19 pullback
  and churns. Re-tuning against the new window was not optional.
- **Single-tier dip, take-profit exits** (TP +150..+400): best worst
  window +$5.88; the take-profit exits the grind far too early.
- **Deep tier** (−120/−150/−200 with its own TP/trail): no effect on
  any of the four windows — the shallow leg already catches those
  bars. Dropped for simplicity.
- **Momentum-only / EMA / RSI / high-frequency scalping**: the kit
  baselines lose −$14.90 to −$107.37 on this window; every
  frequently-trading variant tested loses after ~33 bps round-trip
  costs. Edge lives in one or two patient round trips, not frequency.
- **Bounce confirmation** (wait for a close above the recent low
  before buying a dip): kills the dev trade entirely — the bot buys
  at the bottom, before any bounce exists.
- **Immediate re-entry after a trail exit (no cooldown)**: in a
  synthetic crash it costs an extra ~$12; in the overlapping window
  the 60-bar cooldown improves the result from +$26.92 to +$31.61.
- **Trend trigger +40 bps**: loses −$7.01 on the washout window
  (fires in chop). +60 bps with the 240-minute gate is the lowest
  trigger that stays positive everywhere.

## Honest expectations

The race window is unseen. The bot trades on every full 24-hour window
tested (worst +$12.24 across four), so the dev gate and the guardrails
should clear in most regimes. A washout window pays roughly +$12–36, a
steady uptrend +$21–37, a flat or slowly drifting window roughly −$1
to −$6 (fallback cost only, guardrails still met). A sharp crash
window costs roughly −$28 (about what buy-and-hold loses there) with
drawdown under 3%, far below the 25% cap. The main risk is a window
that falls steadily after the bot buys a dip without recovering — the
200 bps trail caps each leg near −$20 plus costs, and the cooldown
stops it re-buying into the same fall.
