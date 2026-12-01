"""Dip & Grind Rider — a long-only cbBTC bot for make.fun's bars-replay/v1.

The bot watches one-minute closes of CBBTC/USDC and trades whole-cash
round trips. It has two ways in, one way out, and a guardrail fallback:

* Dip leg: the 120-minute return falls to -70 bps or worse. The market
  just washed out; buy the whole cash and ride the recovery.
* Trend leg: the 60-minute return reaches +60 bps while the 240-minute
  return is not negative. A grind that is already running and has not
  turned down; buy the whole cash and ride it.
* Exit: a trailing stop of 200 bps from the highest close seen while
  holding. There is no take-profit target on either leg — the position
  rides until the market gives back 2% from its peak.
* Cooldown: after any exit, no new entry for 60 bars, so the bot never
  re-buys the same falling knife in the same hour.
* Fallback: if nothing has ever been bought by bar 1320, buy once with
  a 60 bps trailing stop, so the entry always clears the one-trade
  guardrail even on a window with no signal.
* No entry after bar 1379, so a position opened at the very end cannot
  be flattened into a closing crash.

All arithmetic is integer basis points on closes. No floats, no clock,
no randomness, no environment, no files: two runs on the same bars give
the same orders, byte for byte.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
BPS = 10000
MAX_SLIPPAGE_BPS = 500

DIP_LOOKBACK = 120
DIP_THRESHOLD_BPS = -70
TREND_LOOKBACK = 60
TREND_THRESHOLD_BPS = 60
TREND_GATE_LOOKBACK = 240
TRAIL_BPS = 200
FALLBACK_BAR = 1320
FALLBACK_TRAIL_BPS = 60
LAST_ENTRY_BAR = 1379
COOLDOWN_BARS = 60


def bps_move(new, old):
    """Signed return of new over old, in basis points, integer math."""
    return (new - old) * BPS // old


class Rider:
    """The strategy state. One instance per run, created from hello."""

    def __init__(self):
        self.closes = []
        self.peak = None
        self.trail_bps = TRAIL_BPS
        self.entries = 0
        self.last_exit_bar = None

    def on_batch(self, state, batch):
        close = state.close(SYMBOL)
        if close is None:
            return None
        for bar in batch.get("bars", []):
            if bar.get("symbol") == SYMBOL:
                self.closes.append(int(bar["c"]))
                break
        holding = state.positions.get(SYMBOL)
        if holding is not None and holding.qty > 0:
            if self.peak is None:
                self.peak = close
            if close > self.peak:
                self.peak = close
            if bps_move(close, self.peak) <= -self.trail_bps:
                self.last_exit_bar = state.seq
                return [
                    {
                        "side": "sell",
                        "symbol": SYMBOL,
                        "qty": holding.qty,
                        "max_slippage_bps": MAX_SLIPPAGE_BPS,
                    }
                ]
            return None
        self.peak = None
        if state.seq > LAST_ENTRY_BAR:
            return None
        if self.last_exit_bar is not None and state.seq - self.last_exit_bar < COOLDOWN_BARS:
            return None
        n = len(self.closes)
        if n > DIP_LOOKBACK:
            if bps_move(close, self.closes[n - 1 - DIP_LOOKBACK]) <= DIP_THRESHOLD_BPS:
                return self._buy(state, TRAIL_BPS)
        if n > TREND_GATE_LOOKBACK:
            up60 = bps_move(close, self.closes[n - 1 - TREND_LOOKBACK])
            up240 = bps_move(close, self.closes[n - 1 - TREND_GATE_LOOKBACK])
            if up60 >= TREND_THRESHOLD_BPS and up240 >= 0:
                return self._buy(state, TRAIL_BPS)
        if state.seq >= FALLBACK_BAR and self.entries == 0:
            return self._buy(state, FALLBACK_TRAIL_BPS)
        return None

    def _buy(self, state, trail_bps):
        self.peak = state.close(SYMBOL)
        self.trail_bps = trail_bps
        self.entries += 1
        return [
            {
                "side": "buy",
                "symbol": SYMBOL,
                "notional_quote_units": state.cash,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }
        ]


def on_hello(state):
    state.rider = Rider()


def on_batch(state, batch):
    return state.rider.on_batch(state, batch)


makefun_bars.run(on_batch, on_hello=on_hello)
