# Trading workflow plan

<!-- DRAFT, second version, checked and corrected 2026-12-29, the old notebooks added the same day, then BBRSI put first and strategy files added after a look at freqtrade, waiting for the maintainer's reading. The first version (Dutch shares, two dashboards) is in notes/. -->

**The goal is to find out whether the workflow works,** not to earn money. An idea goes in, is
tested honestly, gets a verdict, and is recorded. The shares are only material to test it with, so
any free prices will do.

**How we will know it works.** We give it ideas whose answer we already know, and it must get them
right:

| Planted idea | Prices | The workflow must say |
|---|---|---|
| Worthless | Invented: random movement | Not a pass, in at least 95 of 100 invented price sets |
| Worthless, but tuned: its settings are searched until the older prices show a profit | Invented: random movement | Not a pass on the newer prices, in at least 95 of 100 invented price sets |
| Good | Invented, with the effect built in: for the dip idea, a sharp fall that is mostly undone in about 10 days | Pass, in at least 95 of 100 invented price sets |
| Cheating: uses tomorrow's price | Invented | Refused, with the reason |
| Changed after it was locked | Any | Refused, with the reason |

One lucky or unlucky set of prices proves little, so the first three are tried on many sets. The tuned
idea is the mistake the old notebooks made most often; it is the only planted idea that tests the
split into older and newer prices.

Each kind of idea (dip, pairs, trend) gets its own five, on invented prices that fit it.

Only after that does a real idea go in. For a real idea nobody knows the right answer, so its
verdict cannot show that the workflow works.

## Rules that do not change

1. **Programs calculate, agents do not.** Every number comes from tested code.
2. **No orders, not even practice orders at a broker.** Fake money is our own bookkeeping.
3. **Every idea is counted,** failures included.
4. **Real prices, the key, the results of real ideas and your portfolio stay on this computer.** The code, this plan
   and invented prices are public on GitHub.
5. **Agents never see real prices, the key or your portfolio,** neither the driver's agents that build the app nor
   those of Phase 4. They see ideas, trade counts and results. The price source forbids giving its
   prices to AI tools that may keep them or learn from them. So the driver builds and tests with
   invented prices only, and **you** start the download and every run on real prices.

## One app, five parts

One app, not five tools: the parts share the saved prices, the tester and the local dashboard.
Parts 1 to 3 are trading ideas and go through the idea workflow. Parts 4 and 5 are private pages
that give information, not verdicts.

| Part | The question it answers | Uses | Phase |
|---|---|---|---|
| **1. Dip checker** | Does buying after a sharp fall (the BBRSI rule) beat simply holding the share? | Tester, idea workflow | 1 |
| **2. Pairs checker** | Does trading the gap between two similar shares make money after costs? | Tester, idea workflow | 5 |
| **3. Trend checker** | Does following a rising price beat simply holding the share? | Tester, idea workflow | 5 |
| **4. My portfolio** | What do I own, what is it worth, and does it beat an index fund? | Local dashboard | 6 |
| **5. Daily report** | What happened to my shares today, with links to the news? | Local dashboard, daily run | 6 |

```mermaid
flowchart TD
    P["Shared: saved prices"] --> T["Shared: tester and idea workflow"]
    T --> A["1. Dip checker"]
    T --> B["2. Pairs checker"]
    T --> C["3. Trend checker"]
    P --> D["4. My portfolio"]
    P --> E["5. Daily report"]
    A --> L["Shared: local dashboard"]
    B --> L
    C --> L
    D --> L
    E --> L
```

## How an idea moves

```mermaid
flowchart TD
    A["Idea card: rule, reason, pass mark"] --> B{"You approve?"}
    B -->|no| A
    B -->|yes| C["Test on older prices"]
    C --> D{"Mistakes found?"}
    D -->|yes| R["Refused, with the reason"]
    D -->|no| E{"30 trades and a profit after costs?"}
    E -->|no| X["Failed"]
    E -->|yes| F["Lock it, then one test on newer prices"]
    F --> G["Pass, fail or not enough evidence"]
    G -->|pass| H["Fake money, day by day"]
    R --> L["Local dashboard: every idea, every verdict"]
    X --> L
    G --> L
    H --> L
```

## Phases

The work can stop after any of them.

| Phase | What it builds | Done when |
|---|---|---|
| **0. Tester** | Invented prices, the download of real ones, strategy files, next-day trades, costs | Small trades worked out by hand match to the cent, and a missing day, a share split, a spin-off and a future price are each caught. You ran the download once and its report shows no gaps |
| **1. Idea workflow** | Idea card, approval, lock, count of tries, final test, verdict | The five planted ideas get the right answers; then you run the first real idea, BBRSI, and it gets a verdict |
| **2. Local dashboard** | One page on this computer: ideas, verdicts, charts (the price with its bands and the entry and exit marks), and buttons to approve or stop | Every number on it matches the record, and it cannot be opened from another computer |
| **3. Daily run** | New prices after the market closes, and the fake-money account | It ran for ten market days, and a missed day was caught up without a double trade |
| **4. Agents and loop** (optional) | One agent proposes ideas, one looks for mistakes; then a loop with a weekly limit | The checking agent has been counted on tests with planted mistakes. You still approve each final test |
| **5. Pairs and trend checkers** | Parts 2 and 3: two more kinds of idea, each a strategy file in the same tester, and the chart of a pair's gap | Each has its own planted ideas, worthless, tuned, good and cheating, and gets them right; for pairs, a short sale that is still open adds nothing to the account's value. Each real idea gets its verdict later, once there are prices it may be tested on ("The real pairs and trend ideas wait" below) |
| **6. Portfolio and daily report** | Parts 4 and 5, on the local dashboard | A small invented portfolio, with a purchase, a sale and a dividend, matches a sum by hand to the cent; the app refuses a portfolio file placed inside the repository |
| **7. Currencies** | First, BBRSI's chart shows the RSI with its two limits under the price. Then the European Central Bank's rates as a second price source, with their own dates, cost and limit for luck | The planted ideas get the right answers on nine invented currencies; you ran the download and its report shows no gaps; then BBRSI gets a verdict on them |

**The main stopping point is after Phase 2:** by then the question "does the workflow work?" has an
answer. The later phases are worth building only if you want to keep using it. They need not come in
number order: Phase 5 needs Phases 0 to 2, the portfolio needs Phases 0 and 2, and the daily report
also needs Phase 3. No phase needs Phase 4.

## Who builds it

The driver and its loop build the app, as they built woordjes: one pull request per step, checked
on GitHub. (Decided by the maintainer, 2026-12-29.) That is separate from Phase 4, where agents
and a loop work inside the finished app and look for trading ideas.

The repository is public, as the driver needs protected branches and GitHub lists those for private
repositories only from its paid Pro plan. It is created after the maintainer has read this plan.
The kit the driver works with also publishes a page about the building work: pull requests and
checks, no trading results.

## Choices

**Prices: Alpaca's free plan.** US shares, daily, since 2016, corrected by Alpaca for splits, dividends
and spin-offs (its setting `all`; the default corrects nothing), downloaded by a script. It needs a free practice account; the maintainer's works.
Its agreement allows personal, non-commercial use, and says saved prices must be deleted if the
agreement ends. It also limits use to what you declared to Alpaca, so look once at what your account says there.
Prices and the key sit in a folder outside the repository. Invented prices need no
account, so the account is only needed at the end of Phase 0.

**Our own tester, in the shape of freqtrade.** A strategy is one small file with its settings
and three parts it must have: the indicators it needs, when to buy, and when to sell. It may also say
when to sell short and when to buy back, and what its chart draws. The tester does the rest: prices, next-day
trades, costs and the record. Every kind of idea is such a file, so adding one does not change the
tester. Only the shape is taken from freqtrade; see "What freqtrade gives" below.

**First real idea: BBRSI, buy the dip.** Buy when the closing price is below the lower Bollinger
band (20 days, 2 standard deviations) and the RSI (14 days) is under 30. Sell when the RSI is over 70
or the price is above the upper band. The trade happens at the next day's closing price, with the
same amount of money for each trade. The rule comes from the old notebooks and is almost the one in
freqtrade's `BbandRsi`. The settings are the textbook ones, not the notebooks' tuned ones.

It goes first because it is the idea the maintainer believes in most, and the first idea that opens
the newer prices gets the easiest limit for luck: 5%, against 2.5% for the second.

**Its shares: twenty US shares,** chosen by business and not by profit, two from each of ten lines
of business: Coca-Cola and Pepsi, Visa and Mastercard, Home Depot and Lowe's, UPS and FedEx, Exxon
and Chevron, GM and Ford, JPMorgan and Bank of America, Verizon and AT&T, Union Pacific and CSX,
Lockheed and Northrop.

**Currencies first, shares after (2 Jan 2027).** The twenty shares were chosen in December 2026, when
everybody knew they had survived and stayed big. Companies that failed since 2016 are missing, which
makes buying the dip look better than it was. So no real share prices are downloaded until a written
rule draws the shares from a list as it stood at the start of the test, failed companies included.
BBRSI gets its first real test on currencies, where nothing has to be picked:

- **Which:** nine major currencies, all of them: the US dollar, Japanese yen, British pound, Swiss
  franc, Australian, Canadian and New Zealand dollar, Swedish krona and Norwegian krone. Each is treated as
  a share whose price is the euros paid for 10,000 units of it, so that two decimals are enough.
- **Prices:** the daily reference rates of the European Central Bank: free, no account, the bank named
  as the source. It gives them for information and advises against trading on them; nothing is traded
  here. It publishes none on its closing days, so Good Friday to Easter Monday is not a gap.
- **Older and newer:** older is 2016 to 2020, newer is 1 January 2021 to 31 December 2026. With the
  shares' dates, nine currencies would give too few trades: on 25 invented random sets BBRSI made
  about 25 trades from November 2024 and about 66 from January 2021, where 30 are needed.
- **Costs:** 0.05% of each order, assumed, as currencies cost less to trade than shares.
- **Interest is left out.** A currency held earns or costs interest. A dip or trend idea is counted
  against holding the same currencies, which would earn about the same, so most of it cancels out. It
  does not for an idea that sells short: no pairs idea on currencies until interest is counted.
- **Limit for luck:** currencies are other prices than the shares', so they have their own count: 5%
  for the first idea that opens their newer prices, half for the next. The price of that: with two
  markets tried at 5% each, the chance that at least one worthless idea passes is nearly 10%.
- **Before the real test:** the planted ideas are run on nine invented currencies with these dates and
  this cost, and must get the right answers. The pass mark was only tried on twenty shares.
- **Also before the real test:** Day 16 closes the two gaps in the check for a cheat ("Refusing a cheat"
  below). Day 17 builds the currencies and takes up what #222 lists for them.

**Pairs idea, in Phase 5: the same shares as ten pairs.** When the gap between the two of a pair is
unusually wide, buy the cheap one and sell the dear one for the same amount. Unusually wide means
more than 2 standard deviations from the average of the last 60 days; the trade closes when the gap
is back at that average.

**Trend idea, in Phase 5.** Buy when the MACD line (12 and 26 days) crosses above its signal line
(9 days). Sell when it crosses below.

**The real pairs and trend ideas wait.** Phase 5 built both kinds and tried them on planted ideas. Their
real runs (H11.3, H12.2) need the twenty shares, which are not downloaded, so they wait until the written
rule has drawn the shares. On currencies, a pairs idea waits until interest is counted; whether the trend
idea is tried there after BBRSI is the maintainer's to decide. Each
market has its own count, so their limit for luck follows from how many ideas have opened the same
market's newer prices by then (the code still keeps one count for all; Day 17 changes that). The 2.5% and 1.25% in
those two hand-offs counted BBRSI's test on the twenty shares as the first, and no longer hold: that
test is on currencies now. BBRSI still has its final test before the real pairs idea is proposed, as
decided below, though no longer for the 5% that H11.6 gives as the reason.

**Refusing a cheat.** Run the test again with every price after a day changed. If a decision made on
or before that day changes too, the idea used the future and is refused. A locked idea is stored
with a fingerprint of its text and settings; if the fingerprint differs, it is refused.

Two gaps were known, and the maintainer settled both on 2 Jan 2027; Day 16 closes them, before BBRSI's final
test. The check tried only a few days, so a cheat that acts rarely could pass it (H10.4): it now also tests
every day that opens a trade. And it ran on the older prices only (H10.5). The final test runs the same check on the newer prices,
and a refusal there uses up the idea's one opening of them.

**Older and newer prices.** Older: 2016 to 31 October 2024. Newer: 1 November 2024 to
31 December 2026 (so the download comes after that day), opened once for each locked idea.

**Costs: simple and assumed.** 0.1% of each order, and 2% a year to borrow the share that is sold.
No broker is copied, because no real trade is planned.

**Pass mark.** At least 30 trades, a profit after costs, still a profit with costs doubled, and a
chance of luck under 5% (2.5% for the second idea that opens the newer prices, and half again each
time). A loss with 30 or more trades is a fail; everything else is "not enough evidence".

**For dip and trend ideas, profit means: more than holding.** These ideas buy a share and sell it
again, without selling another one against it, so in a rising market almost any of them makes
money. Their profit is counted as what the idea made minus what holding the same shares would have
made with the same amount of money in the market on average. When this plan was written nobody had
tried this way of counting: **the first job of Phase 1 is to try it on invented prices,** as was done for pairs below,
and no real idea goes in before that. Day 4 tried it (30 Dec 2026): of 100 invented price sets each,
a worthless dip idea passed in 3 and a good one in 100.

For pairs, the pass mark was tried on 4,000 invented price sets for each kind of idea, with ten
pairs and the costs above (`python checks/pass_mark.py`):

| Invented idea | Trades | Pass | Fail | Not enough evidence |
|---|---|---|---|---|
| Worthless | 87 | 0.9% | 75% | 24% |
| Weak: the gap halves in 40 days | 98 | 57.5% | 2% | 40% |
| Good: halves in 20 days | 104 | 98% | 0% | 2% |
| Strong: halves in 10 days | 113 | 100% | 0% | 0% |

So a weak but real idea is missed about four times in ten. How much a gap moves each day was
assumed, not measured on real shares.

All three kinds of idea open the same newer prices of a market, so the limit for luck gets stricter with each
one on that market, whatever its kind.

**Portfolio and daily report.** You type in what you bought and sold, and the dividends you
received: date, share, number, price, fees and currency. The app works out what you own, its value
and the gain; you never type those in. It never logs in to a broker. The list sits in the folder
outside the repository, and agents never see it. The report gives prices and links to news. It gives
no advice to buy or sell, and no score for how good or bad the news sounds.

## What the old notebooks give

[TradingBasics](https://github.com/Yusuprozimemet/TradingBasics) holds 26 notebooks from before this
plan. They give ideas to test and mistakes to plant. **No code is copied from them:** 24 of the 26
take prices from Yahoo, which forbids automatic collection, and most use hourly prices, no costs
and tuned settings. What is used is built again as tested code.

| Group | Used in | What is used | What is left out |
|---|---|---|---|
| **1. Pairs trading** (7 notebooks) | Phase 5 | The mistake behind "1,000 euros became 1,775" becomes a test of the tester: only one of the two shares was traded, and the money from a short sale was counted as value. The chart of the gap with entry and exit marks is the model for the dashboard. The rule is the one of the pairs idea | The Dutch pairs, for now: there are no Dutch prices, and those pairs were picked on the same prices they would be tested on. The other exit setting (close at half a standard deviation from the average), because every extra idea halves the limit for luck |
| **2. Bollinger and RSI** (6) | Phase 1 | The tuning that gave "+326%" becomes the planted tuned idea. The rule becomes the first real idea | The tuned settings, the stop-loss and hourly prices |
| **3. Other strategies and predictions** (5) | Phase 5 | The MACD lesson gives the first real trend idea. The market-making notebook charges costs as this plan does, a percentage of each order | Predictions by machine learning and forecasts, and trading within the day. If one comes back, it goes in as an idea card like any other |
| **4. Investing and portfolios** (4) | Phase 6 | The layout of the portfolio file: one list of purchases and sales, one of dividends | Typing in values and gains by hand, fair-value estimates, random mixes of shares, the correlation chart |
| **5. News, data and tools** (4) | Phase 6 | Three news feeds to look at for the daily report: Google News, BBC Business and New York Times Business | The score for how good or bad the news sounds, the download of company accounts, the comparison of AI models, the Telegram test |

## What freqtrade gives

[Freqtrade](https://github.com/freqtrade/freqtrade) is a free trading bot for crypto: 58,500 stars,
a release every month, about 3,000 changes in the last year (looked at on 2026-12-29). We take its
shape and not its code.

| Taken | How |
|---|---|
| A strategy is one small file | Indicators, a buy rule and a sell rule; the tester does the rest |
| The check for using the future | It runs the test again on cut-off prices and compares, as "Refusing a cheat" does here |
| Its folder of strategies that cheat on purpose | Their mistakes, such as scaling by the highest price of the whole history, become extra planted cheats |
| Dry-run and its web page | Here: the fake-money account and the local dashboard |

| Not taken | Why |
|---|---|
| The code itself | 66,000 lines, and 145 of its 335 files deal with crypto exchanges; even its tester loads one. It has nothing for dividends, splits or market hours, and its maintainer does not plan to add shares. Its licence, GPL-3.0, would become ours |
| Free tuning of settings | It only advises checking on other dates. Here the newer prices are locked and every try is counted |
| Real trading | Rule 2: no orders |

## What can go wrong

| Problem | Answer |
|---|---|
| A buy rule looks good only because the market rose | Dip and trend ideas are counted against holding the same shares |
| Tuning and scoring on the same prices | The newer prices open only for a locked idea, once; the planted tuned idea must not pass |
| Many tries: one passes by luck | Every try is counted, and the limit for luck gets stricter |
| Tomorrow's price used today | A signal is traded the next day; the planted cheating idea must be refused |
| A sale booked as profit | Both shares are booked; small trades are checked by hand, one of them with a short sale still open |
| AT&T (April 2022) and FedEx (June 2026) each split off a part of the company, which looks like a price crash | Prices are corrected for spin-offs, and these two dates are checked by a program |
| Corrected old prices change after each new dividend | The daily run downloads the whole history again, never only the last day |
| Alpaca stops or changes | Prices are saved once; another source can be put in its place |
| Portfolio or amounts end up on GitHub | They sit outside the repository, and the app refuses to save or read a portfolio inside it |
| Real shares behave differently from invented ones | Accepted: the planted ideas test the workflow, not the market |
| Shares picked today are the ones that survived | Currencies go first; shares are then drawn by a written rule from a list as it stood at the start, failed companies included |
| Nine currencies move together, so they are fewer than nine separate tests | Accepted, and said beside the verdict |

## For later

- **Left out on purpose:** a public page with trading results, Telegram and real trading. From the
  old notebooks: trading within the day, predictions, fair-value estimates and news scores.
- **Dutch pairs** from the old notebooks, such as Wolters Kluwer/RELX and Aegon/ASR, if a source of
  Dutch prices is found. Only prices from after those searches count as newer prices.

## Checked and not checked

Checked on 2026-12-29:
- Alpaca's [free plan](https://docs.alpaca.markets/docs/about-market-data-api),
  [price corrections](https://docs.alpaca.markets/reference/stockbars) and
  [data agreement](https://alpaca.markets/disclosures/market-data) (version of 19 October 2026).
- Other free sources fit less well: Yahoo forbids automatic collection, Tiingo's free plan forbids
  saving prices, and Alpha Vantage's gives only the last 100 days.

- The old notebooks: none of the ten US pairs is in them. The code of all 26 was searched for the
  twenty share symbols; only Exxon and Coca-Cola appear, each in a list of single shares. Nothing
  was run again.
- Freqtrade: its code was downloaded and measured, and its `BbandRsi` strategy, its notes on the
  future check and the maintainer's answers about shares were read.

Checked since, on invented prices:
- The pass mark for dip ideas (Day 4): the counts are under "For dip and trend ideas" above.
- The planted tuned idea (Day 6): it passed in none of 100 price sets, though its older prices looked
  good enough to open the newer ones in 53.

Not checked:
- No price has been downloaded from Alpaca yet.
- No currency rate has been downloaded from the European Central Bank yet, nor its rules on automatic
  downloads found: its page on reuse names none.
- How many dips real currencies give. The counts above are on invented ones that move 0.5% a day.
- Whether Alpaca has the prices of companies that failed or were bought, and where a list of the big
  US companies as it stood in 2016 comes from. Both are settled before shares are drawn.
- Which prices the free plan gives. Alpaca's [question page](https://docs.alpaca.markets/docs/market-data-faq)
  says prices from all exchanges are free once 15 minutes old; another of its pages says only the
  small IEX exchange is free. The first download settles it.
- Whether Alpaca's correction is right for AT&T and FedEx.
- How many trades BBRSI makes on the twenty real shares in 26 months. On invented prices a good dip
  idea made 74 on average.
- Whether a ready tool for shares (Backtrader, Lean, vectorbt) already does what the tester must do.
  The hour for it was dropped on 30 Dec 2026, since Day 2 had built the tester.
- Whether these US pairs were ever tried outside the old notebooks.
- Where prices come from for shares you own that Alpaca does not have, such as Dutch ones.
- Which news source may be used, and whether it is free. The three feeds from the old notebooks
  are the first to look at; their terms have not been read. Both are settled before Phase 6.

## Course correction after Phase 2

Decided by the maintainer on 31 Dec 2026, after Day 9's close: the work goes on with Phase 5. Days 10 to
13 come first; it stops again after Day 13. Then Day 14's spec is audited, and BBRSI has its final test
before the real pairs idea is proposed. No commitment changes.

## Course correction after Phase 5

Decided by the maintainer on 1 Jan 2027, at the stop after Day 13: the work goes on with Day 14, the
interactive chart. Its spec is audited and rechecked (#202), and takes the maintainer's word on the
page: a click on a chart opens it large, and every mark leads to its trade. They try the chart
themselves before Day 14's closing pull request merges (H14.2). BBRSI still has its final test before the real
pairs idea is proposed. No commitment changes.

Decided by the maintainer on 2 Jan 2027: after Day 14 comes Phase 7, before any real share. Day 15 puts the RSI
under the price in BBRSI's charts, since it changes the strategy file and so has to come before BBRSI is
locked; Day 16 is the currencies (Day 17 since the same day: see below).
BBRSI's first final test is on currencies ("Currencies first, shares after" above). The twenty shares
stay in the code for the invented prices and the tests, and are not downloaded.

Decided by the maintainer on 2 Jan 2027, when Day 16's spec was written: one Day cannot hold both, so Day 16 closes
the two gaps in the check for a cheat and Day 17 is the currencies. Whether the trend idea is tried on currencies
they decide after BBRSI's verdict there.

## Day-by-day specs

The phases are broken into day specs in [`specs/`](specs/). Read
[`specs/README.md`](specs/README.md) for the workflow. Phases 3, 4 and 6 get their Days when the
maintainer chooses one. At the stop after Day 8 the maintainer chose a ninth Day for Phase 2, a
page that reads well, and then Phase 5 (2026-12-31); the same day they asked for an interactive
chart, Phase 5's last Day.

1. Phase 0: Days 1-3.
2. Phase 1: Days 4-6.
3. Phase 2: Days 7-9. **Stop and evaluate.**
4. Phase 5: Days 10-13. **Stop and evaluate.**
5. Phase 5: Day 14.
6. Phase 7: Days 15-17. **Stop and evaluate.**
