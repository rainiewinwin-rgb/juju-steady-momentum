# Juju Steady Momentum

[![make.fun](https://make.fun/badge/predicted-stocks-week-01.svg)](https://make.fun/bounty/predicted-stocks-week-01)
[![rank](https://make.fun/badge/predicted-stocks-week-01/rainiewinwin-rgb/juju-steady-momentum/rank.svg)](https://make.fun/bounty/predicted-stocks-week-01)
[![reward](https://make.fun/badge/predicted-stocks-week-01/rainiewinwin-rgb/juju-steady-momentum/reward.svg)](https://make.fun/bounty/predicted-stocks-week-01)

Live US equities paper-trading bot for predicted.gg, entered in the
make.fun bounty [Race a live US equities bot on predicted.gg for a week](https://make.fun/bounty/predicted-stocks-week-01).

Steady momentum under MPPM (gamma=10): at most two liquid mega-cap
positions at 15-20% of equity each, entries only on a first-15-minute
breakout above VWAP after 09:45 ET, -2% stop, +3% partial take-profit,
flat before the final close. Every order is tagged `mf1.<commit8>.<n>`.

Run the grader entrypoint: `node main.ts` (copies PREDICTED.json to /output).
Run the bot dry-run: `python3 bot.py --commit8 <commit8> --quotes quotes.json`.
Paper trading only; no real money. API key via CT_API_KEY, never committed.
