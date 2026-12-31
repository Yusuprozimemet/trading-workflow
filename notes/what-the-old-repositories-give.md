# What two old repositories give Days 9 to 13

Read on 31 Dec 2026, at the stop after Phase 2, for the specs still to write: a Day 9 for a
readable page, then Phase 5 (short sales and the future check, pairs, trend, the gap chart). The
maintainer chose that order the same day. If this note and [plan.md](../plan.md) disagree,
plan.md is right. Nothing here is a spec: each Day's spec decides what it takes, and its auditor
checks it.

**No code is copied from either repository.** The notebooks are the maintainer's own, and plan.md
already says what is used is built again as tested code. freqtrade-strategies is GPL-3.0, so only
ideas, settings as numbers and mistakes in words are taken.

## How it was read, and how far to trust it

- [TradingBasics](https://github.com/Yusuprozimemet/TradingBasics): 22 of its 26 notebooks, the
  code and the words only. The outputs of the code were removed first. The words were kept, and
  in places they hold prices and results of real shares typed in by hand (in `pair_trading`, a
  worked example and figures for named pairs); three screenshots kept as text were not decoded.
  None of that is repeated here. Three reading agents, one group of notebooks each.
- [freqtrade-strategies](https://github.com/freqtrade/freqtrade-strategies), last commit
  2026-12-05: its README, its `lookahead_bias` folder and the Bollinger and MACD strategies
  closely; most of the rest of its 68 strategy files only searched.
- **Read, not run.** What a notebook "does" below is what a reader worked out from its code.
  Where a reader guessed, the line says "a guess".
- **Tested** means the session wrote the strategy and ran it on invented prices: only the
  section "The future check" below.
- Not read: `financial_report_`, `FinancialScrapingTool`, `Sentiment_analysis` and
  `Test_for_different_LLM` (Phase 6). Skimmed, not read whole: `SVMstrategy`, `market_making`,
  `Adam_Khoo_style_analysis`, and the later copies in `multi_Stock_BBRSI_Strategy`,
  `multiBBRSI_stoploss_added` and `trading_paris_by_sectors`.
- The track-reviewer checked twelve of the findings against the same text copies, and each held.
  The rest was not checked a second time.

## The future check, tested

`uses_the_future` in `app/future.py` multiplies every share's later closes by 2 and by 0.5, on 9
days, and refuses a strategy whose earlier decisions change. Fourteen strategy files were run on
`invent(seed, "random")`, seeds 1 to 3, against that check and three other ways of making it.
The number is on how many of the three seeds the strategy was refused.

| Strategy | Today: all shares together | Also every second share | Each later price its own factor | Prices cut off after the day |
|---|---:|---:|---:|---:|
| z-score of the log gap of two shares, against the whole history's mean and deviation | 0 | 3 | 3 | 3 |
| the gap of two shares read 5 days ahead | 0 | 3 | 3 | 3 |
| buy the five shares with the best change tomorrow | 0 | 3 | 3 | 3 |
| gap = A − B × (mean of A ÷ mean of B), means over all days; 60-day z-score on top | 3 | 3 | 3 | 3 |
| gap = A − B × the slope of A on B fitted on all days; 60-day z-score on top | 3 | 3 | 3 | 3 |
| both prices scaled to 0–1 by the whole history's lowest and highest; 60-day z-score on top | 3 | 3 | 3 | 3 |
| buy when today's change is under the 10th percentile of every day's change | 3 | 3 | 3 | 3 |
| RSI scaled to 0–1 by its whole-history lowest and highest, bought under 0.25 | 3 | 3 | 3 | 3 |
| buy when RSI is under 30 and tomorrow's close is higher | 3 | 3 | 3 | 3 |
| honest pair: 60-day z-score of the log gap | 0 | 0 | 0 | 0 |
| `strategies/bbrsi.py` | 0 | 0 | 0 | 0 |
| `planted/tomorrow.py` | 3 | 3 | 3 | 3 |
| `planted/centred_average.py` | 3 | 3 | 3 | 3 |
| `planted/whole_history_high.py` | 3 | 3 | 3 | 3 |

- **Today's check lets three cheats through.** Each compares shares with each other, so a factor
  shared by all of them cancels.
- **Each of the other three ways refused all nine cheats** and let the two honest strategies
  through. "Cut off" computes the decisions again on the prices up to the day and compares; it is
  what plan.md says freqtrade does, and the simplest to state.
- A pair here is two neighbours in the share order (columns 0 and 1, 2 and 3). "Every second
  share" was not tried on a pair of two even columns, and should miss it: a guess.
- A reader expected today's check to miss the percentile, the scaled RSI and the rare peek. It
  refused all three on these seeds.
- **Limits.** Three seeds, one kind of invented prices, 9 days. The first column was run through
  the app's own function for ten of the fourteen and through a scratch copy for all; they agreed.
  The other columns are scratch code. The scratch files are gone: a Day that leans on this table
  builds the strategies again and sees its test red first.
- Not tested: a strategy that reads only the number of days, not their prices. Multiplying
  cannot see it; cutting off should: a guess.

## Day 9: a page that reads well

Today the page has no style block, prints settings and shares as JSON, labels with code names
(`pass_mark`, `above_holding_costs_doubled`), prints luck with 17 digits and lists 40 chart links;
a chart has no dates, prices, title or legend and stretches with the window. Seen in a browser on
an invented home on 31 Dec 2026.

From `nice_charts`, a hand-written style block for a page of this kind. Its script and the outside
library it loads are left out.

- Page `#f5f5f5`, text `#333` and `#666`, the system's own font; a white container at most 1200px
  wide, corners 10px, padding 20px.
- A state pill: padding 8px 16px, corners 20px, bold; green `#dcfce7` with text `#166534`, red
  `#fee2e2` with text `#991b1b`.
- Number cards in a grid, `repeat(auto-fit, minmax(200px, 1fr))`, gap 16px: the value at 24px, its
  label smaller in `#666`.
- Small charts in a grid, `repeat(auto-fit, minmax(300px, 1fr))`, gap 20px: three a row at 1200px.
- A row with a 4px left border, green `#22c55e` or red `#ef4444`, for a test that passed or failed.

From the BBRSI notebooks, the chart:

- Two panels on one date axis, about 70% and 30% of the height: the close with both bands and the
  area between them shaded lightly; under it the RSI with dashed lines at the idea's own buy and
  sell settings, not always 30 and 70.
- A buy is a green triangle pointing up, a sell a red one pointing down. With closes only, set
  the triangle a few pixels under or over the line.
- Days placed by their number, ticks labelled with dates, so weekends leave no gap.
- The title carries the share and the test's numbers.
- One notebook draws every share on one chart in the same colours, and it cannot be read: one
  small chart a share.

Numbers the notebooks show that the page does not: the amount from holding beside the idea's own,
and a list of trades under a chart (day, buy or sell, price, amount), closed until opened.

Faults in the notebooks' own numbers, to avoid: trades counted as changes of position, which
counts buys and sells apart and adds one; an average over shares that counts a share with few
trades as zero; a largest fall worked out from daily changes and not from the account's value.

## Day 10: short sales and the future check

From `pair_trading`, which makes the mistake plan.md names beside "1,000 euros became 1,775":
one share of the two traded, and a short sale's money counted as value. Whether it is the
notebook that figure came from was not checked. Each is a mistake a hand-worked trade can show:

- **A short sale closed by selling again.** An exit's side is taken from where the gap is, not
  from what is open. Invented example: 1,000 in cash, 40 shares sold short at 5.00 and bought back
  at 5.00, 0.1% an order. Right: 1,000 − 0.20 − 0.20 = 999.60. The notebook's code gives 1,400, by
  a reader's working, not run.
- **An open short valued as cash plus the shares**, as if they were owned.
- **The second share rounded down to no shares**, because one share cost about a hundred times
  the other. This is why only one share was traded.
- **Profit with the wrong sign** for the side that was open.
- **An exit scored against the last entry in the list**, even one dated after the exit.
- **A trade still open at the end dropped**, so an open loss disappears.
- A signal filled at its own day's close. No cost or borrowing charge in any pairs notebook.

For the future check, see the table above.

## Day 11: pairs

- **The gap.** The notebooks use five: A − B, A ÷ B, log A − log B, A − ratio × B, and a z-score
  of the ratio. Only the ratio and the log difference need no fitted number. plan.md's rule is the
  notebooks' band rule with 60 days for their 20.
- **Equal amounts need part-shares.** A spec should have a pair with very unequal prices.
- **One trade a pair**, and the last day closes it or reports it open.
- **Planted cheats:** the three in the table that fit a number on all days (ratio of means,
  regression slope, scaling by lowest and highest); the whole-history z-score; and a centred
  252-day average, from `TimeSeriesAnalysis`.
- **Planted tuned ideas:** the best pair of N shares, the tries counted as a search of settings
  is (the notebooks tried 1,225 and 4,656 pairs at a 5% limit); a ratio typed in from the same
  history, which no future check can see; pairs chosen on a period that holds the days traded.
- **Planted worthless pair:** two shares that each drift on their own. Their prices correlate
  highly, which is how the notebooks chose pairs, and the gap never comes back.
- **The good pair.** No notebook invents prices. One works out a gap's half-life: regress the
  day's change of the gap on yesterday's gap; half-life = −ln 2 ÷ slope. Run backwards, it plants
  a gap pulled to its average each day on a shared random walk, and the planted half-life can be
  checked to come back: a reader's construction, not in a notebook.
- **A planted "not enough evidence":** one notebook stops after its first exit, so one trade is
  all its evidence.
- Two tests on two gaps disagree about one pair in a notebook, and its summary keeps the
  favourable one: a reason to keep such tests out of a verdict. plan.md says nothing about them.

## Day 12: trend

"The MACD lesson" is thinner than plan.md's table suggests: `MomentumTrading` explains MACD and
draws it, with no trade, no cost and no comparison with holding. `strategies` holds no MACD.

Three things the notebooks and freqtrade-strategies get differently, so a spec must say:

- **The sign.** One place says the 12-day average minus the 26-day, another the reverse. A check:
  the MACD line is above zero on prices that rise steadily.
- **A crossing, not a state.** "Buy while MACD is above its signal line" fires on the first day
  and again the day after every exit. A crossing is: at or below yesterday, above today.
  freqtrade-strategies has both, in `MACDStrategy` and `MACDStrategy_crossed`.
- **The first days.** Three notebooks start the averages three ways. Fix one with a hand-worked
  example, and give no signal before the averages have enough days.

Planted cheats for trend: MACD on prices moved one day earlier (it trades at the signal's own
close); the MACD's histogram less its whole-history mean, over its whole-history deviation; a
breakout measured against the whole history's highest close; tomorrow's change kept as an
indicator.

A planted tuned trend idea: every strategy in freqtrade-strategies that works out a MACD with
its signal line uses 12, 26 and 9, and none searches them. Nearby searches there: a fast average of 5 to 15 days and a slow one of 15 to 30.
The notebooks search a grid, keep the best and report it on the same prices; settings pasted to
four decimals, some outside the range they started in, are the sign.

The good trend prices do not exist and no notebook invents any. A reader's guess: a drift that
keeps its sign for stretches several times 26 days, both up and down (holding wins on prices that
only rise), with the worthless set the same noise and no drift.

## Day 13: the gap chart

- One panel: the gap, its average and both bands, with a mark for each entry and exit and one
  legend entry a kind. Or two panels: both prices above, the z-score below, where the thresholds
  are level lines.
- The notebooks mark every day past a threshold, or only the first mark of each kind. A test:
  the marks number the tester's trades, and entries and exits alternate.

## From freqtrade-strategies, beyond the Days

- **Its four deliberate cheats are one mistake:** scaling by the lowest and highest of the whole
  history. `planted/whole_history_high.py` is already of that kind. None reads a later row.
- **Its `BbandRsi` is not our rule.** It builds the bands on (high + low + close) ÷ 3, sells on
  RSI over 70 alone, and has a profit target and a stop. No strategy there sells on "RSI over 70
  or close above the upper band".
- **Most of its strategies do not fit:** they need highs, lows or volume, and exit by profit
  tables and stops.
- **Worth imitating:** the rule stated at the top of the file as two lines, buy and sell, to
  check against the code; each setting declared with its lowest, highest and usual value, so the
  size of a search can be counted; the number of first days an idea needs, declared and tested by
  cutting the past.
- **Mistakes seen there, to check for here:** a name that lies (`sma_50` holding 200 days); a
  usual value outside its own range; a sell rule that can never fire; a rule that depends on the
  price's unit; an average profit quoted without the median or the number of trades.

## For our own BBRSI

The notebooks work out the RSI three ways (a plain 14-day average, two smoothed ones started
differently) and the bands with the deviation that divides by n − 1; numpy's divides by n unless
told. Each gives other buy days. `strategies/bbrsi.py` on `main` at `b0cb096` uses numpy's own
deviation and starts the RSI from a 14-day average. Whether a spec states either choice was not
checked.

## Later phases, not chosen yet

- **Fake money (Phase 3).** The notebooks' account lives in memory and books every trade again
  on each run, with no day on a trade. So: a booked day is known by its date, a second run changes
  nothing, and missed days are caught up in order. A missing day is not a flat day.
- **Portfolio (Phase 6).** `portofolio_tracker` types in a total beside number, price and fees,
  so they can disagree; it has no currency column in its list of purchases and sales, and no sale.
  Its holdings are a third list typed by hand.

## Rules on closes only, for a later idea card

Each is a new idea, and every idea that opens the newer prices halves the limit for luck.

- An 8-day average crossing a 21-day one; or a 14-day above a 28-day, as a state.
- The close crossing its 20-day average.
- The 12-day average over the 26-day, less 1, inside a band: the same across shares of any price.
- Close above the 50-day average and that above the 200-day, as a filter for a rising share.
- A close above the highest of the last 60 closes.
- Close less the close 10 days before.
