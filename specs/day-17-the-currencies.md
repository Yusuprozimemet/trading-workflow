# Day 17 — The currencies

**Phase:** 7 · **Depends on:** Day 16 · **Expected PRs:** 8

## Goal
An idea can be tried, locked and finally tested on nine currencies, with their own dates, cost and limit for
luck, and the planted ideas get the right answers there, so that BBRSI's first real test can be run.

## In scope
- `checks/currency_trades.py`: the trade counts that the dates rest on, before anything is built on them.
- `app/currency_prices.py`: nine invented currencies, and the days the bank is closed.
- `app/market.py`: what the two markets differ in, in one place.
- `app/ideas.py`, `app/__main__.py`, `app/page.py`: a card's market, its dates, its cost and its count.
- `app/rates.py`: the European Central Bank's rates as a second price source, and the word `rates`.
- `app/planted_currencies.py`: the planted dip ideas on the nine, and `planted currencies`.
- `app/prices.py`: the bank's closing days in `check`.
- `tests/shards.py` and `.github/workflows/tests.yml`: a shard for the currencies' planted sets.
- `ideas/bbrsi-currencies.json`: BBRSI's card for the currencies.

## Out of scope
- The download of real rates and every run on them — the maintainer (H17.1).
- The trend idea on currencies — the maintainer decides after BBRSI's verdict (H17.2).
- A pairs idea on currencies — not until interest is counted (`plan.md`).
- The written rule that draws the shares — no Day yet.
- `python -m app invent` for currencies: the tests and the planted ideas call the function.

## Tracks

| Track | Owner | Work |
|---|---|---|
| 0 | | the invented currencies and the trade counts: C17.1, C17.2 |
| A | | the markets, their dates and cost in the workflow, the bank's calendar: C17.3–C17.5, C17.8, C17.13, C17.22 |
| B | | the closed newer prices, the count, the page: C17.6, C17.7, C17.9, C17.10 |
| C | | the bank's rates: C17.11, C17.12, C17.14, C17.15 |
| D | | the planted sets on the nine, and their shard: C17.16–C17.18 |
| E | | the cheats, the command and BBRSI's card: C17.19–C17.21 |

**Room.** `app/__main__.py`, `app/page.py` and `app/ideas.py` are near the limit of 400 lines. So the parser and the
handler of `rates` stand in `app/rates.py`, the refusals of a card in `app/market.py`, and the page's sentence in `app/summary.py`.

**The tests' files.** Track 0: `tests/test_currency_prices.py`. Tracks A and B: `tests/test_market.py`. Track C:
`tests/test_rates.py`, and C17.15 in `tests/test_no_orders.py`. Tracks D and E: `tests/test_planted_currencies.py`.

**Track 0 may stop the Day.** If `checks/currency_trades.py` does not print the two counts of C17.1, nothing else
is built: the session stops and tells the maintainer, since `plan.md`'s dates rest on them.

## The currencies, exactly

**The nine,** in this order: `USD`, `JPY`, `GBP`, `CHF`, `AUD`, `CAD`, `NZD`, `SEK`, `NOK`. A price is the euros paid
for 10,000 units, to the cent, half up: 10,000 divided by the bank's rate, which is units for one euro.

**The bank's closing days:** Saturdays, Sundays, 1 January, Good Friday, Easter Monday, 1 May, 25 and 26 December.
Every other day from 2016-01-04 to 2026-12-31 is a day of the set: 2,816, of which 1,279 up to 2020-12-31.

**Invented currencies.** `invent_currencies(seed, kind)`, kind `random` or `dip`, is made as `invent` makes shares,
from the same source of random numbers, on those days, for nine, with 10,000.00 in place of the 100.00 before the first day. What differs besides: no rise on average, 0.5% a day
in place of 1.3%, and for `dip` a fall of 4% followed by 0.32% a day for 10 days, as often as for shares (1 day in 60).

**A market** (`app/market.py`; the plural would read as an address to `tests/test_no_orders.py`) is a name, its older prices' last day, its newer prices' first and last day, and its cost:

| Market | Older to | Newer | Cost of each order |
|---|---|---|---|
| `shares` | 2024-10-31 | 2024-11-01 to 2026-12-31 | 0.001 |
| `currencies` | 2020-12-31 | 2021-01-01 to 2026-12-31 | 0.0005 |

`market_of(names)` gives `currencies` when every name is one of the nine, `shares` when none is, and refuses a
mix with `a card holds shares or currencies, not both`. A card names no market: it follows from its shares, so a
card cannot claim the easier dates or count. `propose` refuses a currency card that lacks one of the nine with
`an idea on currencies takes all nine`, and one of kind `pairs` or `trend` with
`only a dip idea can go on currencies yet`. When more than one holds, the order is: the mix, the nine, the kind. They come
after `propose`'s own refusals of today. A stored card with no readable shares counts as `shares` on the page, and a
chart of an unknown test still answers 404 first.

**Where the shares' values stand today,** each read in the code of `a26204d`:

| Place | Today | After |
|---|---|---|
| `app/ideas.py:29,31,32` | `LAST_OLDER`, `FIRST_NEWER`, `LAST_NEWER` | the workflow uses the card's market; the names stay, read from the market `shares`, for the four test files that use them |
| `app/ideas.py`, both calls of `run` | the tester's default cost | the card's market |
| `app/ideas.py`, `final` | one count of opened ideas | one for each market |
| `app/__main__.py`, `_closed` | `test` and `future` cut a real folder at 2024-10-31 | the folder's market: on currencies the old cut would show 2021 to 2024 |
| `app/__main__.py`, `_test` | the tester's default cost | the folder's market |
| `app/prices.py`, `check` | more than 4 days without a price is a gap | the bank's calendar for a folder of currencies |
| `app/planted.py`, `_card`, `one_set`, `cheat`, `changed_after_its_lock` | the twenty shares and `invent` | take the names and the prices from their caller; the shares' answers stay |
| `app/download.py`, `refusal` and `download` | a key file; a first line on splits and a feed | the key and the first line are given by the caller |
| `app/page.py`, `_tests` | the charts' last days | the card's market |
| `app/__main__.py:279`, `app/pairs_judgment.py:55`, `app/trend_judgment.py:27` | trials of the pass mark on invented shares | the same dates, read from the market `shares` |
| `app/tester.py:268` | `cost_rate="0.001"` | stays: a hand trade's default |
| `checks/pass_mark_trend.py:37` | its own dates | stays: a trial on shares, already run |

**The count.** An `opened` line gains `market`. `opened_before` and `limit` count the ideas that opened the same
market's newer prices. An `opened` line with no `market`, from before this Day, counts as `shares`.

**Recorded breaks.** A track that rewrites the line a recorded break of an earlier Day finds re-records it in its PR:
Track A `day-05.json`'s on `LAST_OLDER`, `FIRST_NEWER` and `LAST_NEWER` (C05.6, C05.12, C05.17) and `day-01.json`'s on the gap (C01.6);
Track B `day-05.json`'s on the count (C05.15, C05.16), on `_closed` (C05.19) and `day-12.json`'s on `the_limit`;
Track C `day-08.json`'s on `ALLOWED`, and `day-03.json`'s on `if _inside(key_file):` (C03.7). Any break that Day 16 records on a line this Day
rewrites (`first` in `final`; `cheat`, `one_set` and `changed_after_its_lock`) is re-recorded by the track that rewrites it.

**The download.** `python -m app rates --out <folder> --end 2026-12-31`, with `--url` for tests, which replaces the whole address up to the `?`. It needs no
key. It asks once, writes nothing until the answer is whole, and writes one file a currency and
`download-report.txt`, whose first line is `asked: 9 currencies, 2016-01-01 to 2026-12-31, euros for 10,000 units,
source: European Central Bank`. The rest of the report is as for shares, a
currency with no rows included (`NOK: no prices`, exit 1). A row whose rate is empty or `NaN` gives no price: on a closing day
that is as it should be, on any other `check` reports the day.

**A missing day.** When every file of a folder is one of the nine, however many there are, `check` knows the bank's calendar. A day
of it between the folder's first and last with no price in any file gives `<day>: no prices, and the bank was open`. A price on a
closing day on a weekday gives `<name>: <day> is a closing day of the bank`, and that day is not a day of the set, as a weekend's is
not, so no other file misses it. The shares' rule of more than 4 days stays for every other folder.

**Beside the verdict.** The page of a currency idea says, under its verdict: `Prices: European Central Bank
reference rates. Nine currencies move together, so they are fewer than nine separate tests.`

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [ ] C17.1 **new** — `python -m checks.currency_trades` runs BBRSI with the app's own tester on `random` seeds 1000 to
      1024 and prints `from 2024-11-01: 24.6 trades on average, 23 of 25 sets under 30` and `from 2021-01-01: 65.9 trades on
      average, 0 of 25 sets under 30`. It exits 1 when the first average is not between 23 and 27 or the second not between
      63 and 69. Red today: no such module.
      Test: `CurrencyTradesTest.test_the_counts_the_dates_rest_on`
      Plan: N06 "about 25 trades from November 2024 and about 66 from January 2021"
- [ ] C17.2 **new** — `invent_currencies` gives the nine in order, on 2,816 days, 1,279 of them up to 2020-12-31;
      2020-04-10, 2020-04-13, 2020-05-01 and 2018-12-26 are not among them and 2018-12-24 is; the same seed gives the same closes twice,
      and the `dip` set of seed 5000 has falls and the `random` set none. Red today: no such function.
      Test: `InventedCurrenciesTest.test_the_days_and_the_prices`
      Plan: N09 "the planted ideas are run on nine invented currencies"; N05 "Good Friday to Easter Monday is not a gap"
- [ ] C17.3 **new** — `market_of` gives each market for its names and refuses a mix; `propose` refuses, each with its
      sentence and writing nothing: a mix, eight of the nine, and kinds `pairs` and `trend` on the nine. Red today: no
      such function, and each card is accepted.
      Test: `MarketTest.test_the_market_of_a_card`
      Plan: N04 "nine major currencies, all of them"; N11 "no pairs idea on currencies until interest is counted"
- [ ] C17.4 **new** — For BBRSI on the nine, seed 5000 of `dip`: the try's record file ends on 2020-12-31 and the final
      test's runs from 2021-01-04 to 2026-12-31; the check in `final` is handed `first` 2021-01-01; `final` on prices that end before
      2026-12-31 is refused. Red today: the try ends on 2024-10-31.
      Test: `MarketTest.test_the_currencies_dates`
      Plan: N06 "older is 2016 to 2020, newer is 1 January 2021 to 31 December 2026"; P31 "opened once for each locked idea"
- [ ] C17.5 **new** — The try's and the final test's record files of C17.4 hold `cost_rate` `0.0005`, and a first buy of
      1,000.00 costs 0.50; those of a share idea hold `0.001`. `python -m app test` on a folder of the nine
      charges 0.50 too. Red today: 1.00 and `0.001`.
      Test: `MarketTest.test_the_currencies_cost`
      Plan: N07 "0.05% of each order"
- [ ] C17.6 **new** — On a folder with no `invented.txt`, `python -m app test` and `python -m app future` use the days up to
      2020-12-31 when it holds the nine, and up to 2024-10-31 when it holds shares, and `test` prints
      `the newer prices stay closed: they open for a locked idea, once` after its line; with `invented.txt` they use every
      day. Red today, once C17.13 is in: on the nine they use the days to 2024-10-31.
      Replaces: C05.19 — was: every folder with no `invented.txt` is used up to 2024-10-31
      Test: `MarketCommandTest.test_the_newer_prices_stay_closed`
      Plan: P42 "The newer prices open only for a locked idea, once"; N06 "newer is 1 January 2021"
- [ ] C17.7 **new** — In one home, three share ideas and two currency ideas are finally tested in turn, shares first. The
      `opened` lines hold limits 0.05, 0.025, 0.0125, 0.05, 0.025 and their `market`. In a home whose one `opened` line has no
      `market`, the next share idea gets 0.025 and the next currency idea 0.05. Each verdict line holds its `opened` line's limit.
      Red today: the two currency ideas get 0.00625 and 0.003125.
      Replaces: C05.15 — was: one count of opened ideas for a home, whatever their shares
      Test: `MarketTest.test_each_market_has_its_count`
      Plan: N08 "so they have their own count"; P43 "the limit for luck gets stricter"
- [ ] C17.8 **new** — In `app/`, the dates 2024-10-31, 2024-11-01, 2020-12-31 and 2021-01-01 are written as
      `datetime.date(...)` only in `app/market.py`. Red today: four files hold one.
      Test: `MarketTest.test_the_dates_stand_in_one_place`
      Plan: N06 "older is 2016 to 2020, newer is 1 January 2021 to 31 December 2026"
- [ ] C17.9 **new** — On the page of C17.4's idea, with its folder as `--prices`, the prices of a try's chart are cut at 2020-12-31 and the
      final test's at 2026-12-31: a function of the test's in place of `app.ideas._cut` records the last day it is handed and calls
      the real one. For a share idea's try it is 2024-10-31, so C08.14 stays as it is. Red today, once Track A is in: 2024-10-31 for the
      currencies' try.
      Test: `MarketTest.test_a_trys_chart_stops_at_the_older_prices`
      Plan: P42 "The newer prices open only for a locked idea, once"; P21 "Every number on it matches the record"
- [ ] C17.10 **new** — The page of a currency idea with a verdict holds the sentence of "Beside the verdict" once;
      that of a share idea does not. Red today: neither does.
      Test: `MarketTest.test_what_stands_beside_the_verdict`
      Plan: N10 "said beside the verdict"; N05 "the bank named as the source"
- [ ] C17.11 **new** — Against a server of the test's on 127.0.0.1, `rates` sends one request, with no key, that names the nine,
      the daily rate against the euro, and both dates; an answer with invented rates 1.25 for the dollar and 160 for the yen writes
      `8000.00` and `62.50`. Red today: `invalid choice: 'rates'`.
      Test: `RatesTest.test_the_request_and_the_price`
      Plan: N05 "the daily reference rates of the European Central Bank"; N04 "the euros paid for 10,000 units"
- [ ] C17.12 **new** — `rates` prints one line, exits 1 and writes nothing for: a folder inside the repository; an `--end` that has
      not passed; an answer 503, `the European Central Bank answered 503`; an answer with no rate column,
      `the European Central Bank's answer has no OBS_VALUE`. The first two send no request. Red today: as C17.11.
      Test: `RatesTest.test_what_it_refuses`
      Plan: P12 "stay on this computer"; P23 "in a folder outside the repository"
- [ ] C17.13 **new** — `check` finds nothing in a folder saved from `invent_currencies(1, "random")`. With one open day taken from every
      file, one from a single file, or a price on Good Friday 2020 added to `USD.csv`, it gives exactly one line for each, as said above.
      A folder of shares with 5 days between two prices still gives the shares' line. Red today: the
      saved folder has a gap of 5 days at Easter 2016.
      Test: `MarketTest.test_closing_days_are_no_gaps`
      Plan: N05 "It publishes none on its closing days, so Good Friday to Easter Monday is not a gap"
- [ ] C17.14 **new** — An answer that holds all 2,816 days for the nine gives the report's first line, nine lines
      `<name>: 2816 days, 2016-01-04 to 2026-12-31`, and `no gaps`, exit 0. Rows with an empty rate
      and with `NaN` on Good Friday 2020 change nothing; an empty or a `NaN` rate on an open day gives that currency's missing day, exit 1.
      Red today: as C17.11.
      Test: `RatesTest.test_the_report`
      Plan: N05 "the daily reference rates of the European Central Bank"; P17 "its report shows no gaps"
- [ ] C17.15 **new** — The addresses named in the files of `app/` and `strategies/` are exactly `data.alpaca.markets`, `data-api.ecb.europa.eu` and
      `127.0.0.1`. Red today: the bank's is not among them.
      Replaces: C03.13 — was: no address other than `data.alpaca.markets` and `127.0.0.1`
      Test: `NoOrdersTest.test_the_addresses_are_exactly_three`
      Plan: P10 "No orders, not even practice orders at a broker"
- [ ] C17.16 **new** — On the nine, the worthless idea is not a pass in at least 95 of seeds 1000 to 1099. Red today: no such module.
      Test: `PlantedCurrenciesTest.test_worthless_does_not_pass`
      Plan: N09 "must get the right answers"; P02 "Not a pass, in at least 95 of 100"
- [ ] C17.17 **new** — On the nine, the tuned idea, 27 tries, is not a pass in at least 95 of the same seeds, and in at least 30 of them it
      reaches the newer prices. Red today: as C17.16.
      Test: `PlantedCurrenciesTest.test_tuned_does_not_pass`
      Plan: N09 "must get the right answers"; P03 "Not a pass on the newer prices"
- [ ] C17.18 **new** — On the nine, the good idea is a pass in at least 95 of seeds 5000 to 5099, and seed 5000 is one with the
      whole check of Day 16. Red today: as C17.16.
      Test: `PlantedCurrenciesTest.test_good_passes`
      Plan: N09 "must get the right answers"; P04 "Pass, in at least 95 of 100"
- [ ] C17.19 **new** — On the nine, Day 16's four dip cheats end `refused` with a reason that starts with `used the future: `: the first
      three on seed 1 of `random`, `rare_rise.py` on seed 5031 of `dip`, where the check without the
      days that open a trade finds nothing, neither on the older prices nor on all of them; it makes no try and no opening. The idea
      changed after its lock ends `refused`; not changed, it ends `pass`. Red today: Track D's module runs no cheat.
      Test: `PlantedCurrenciesTest.test_the_cheats_and_the_changed_idea`
      Plan: N09 "must get the right answers"; P05 "Refused, with the reason"
- [ ] C17.20 **new** — With stand-in results, `main(["planted", "currencies"])` prints Day 16's eight lines and returns 0, and 1
      when one answer is wrong. Red today: `invalid choice: 'currencies'`.
      Test: `PlantedCurrenciesTest.test_the_command`
      Plan: N09 "the planted ideas are run on nine invented currencies"
- [ ] C17.21 **new** — `propose` accepts `ideas/bbrsi-currencies.json`: kind `dip`, the nine, and the rule, strategy file and settings of
      `ideas/bbrsi.json`. Red today: no such file.
      Test: `PlantedCurrenciesTest.test_bbrsis_card`
      Plan: N04 "nine major currencies, all of them"
- [ ] C17.22 **hold** — Share ideas keep their numbers: this Day edits none of `tests/test_final.py`, `tests/test_ideas.py`,
      `tests/test_planted.py`, `tests/test_pairs_idea.py` and `tests/test_trend_idea.py`, and they pass. A real folder of shares stays closed
      after 2024-10-31. No file of `app/` or `strategies/` holds `/orders` or `paper-api`, a made-up address is still found by its file, and `borders` is no
      order. Track B breaks it once: every count of earlier openings made 0.
      Test: `FinalTest.test_the_limit_halves_with_each_idea`, `CommandTest.test_newer_prices_stay_closed_outside_the_workflow`,
      `NoOrdersTest.test_no_order_address` and `NoOrdersTest.test_borders_is_not_an_order`
      Plan: P31 "opened once for each locked idea"; P34 "chance of luck under 5%"

## Verify
```bash
python -m checks.currency_trades
python -m unittest discover -s tests -p "test_currency_prices.py"
python -m unittest discover -s tests -p "test_market.py"
python -m unittest discover -s tests -p "test_rates.py"
python -m unittest discover -s tests -p "test_no_orders.py"
python -m unittest discover -s tests -p "test_planted_currencies.py"
```

## Notes
- **Tried before it was written,** outside the repository on 2 Jan 2027, on the invented currencies above, with these dates and
  this cost, by the writer and again by the spec-auditor, whose numbers these are. The whole way over, but with no lock and no check for a
  cheat: worthless 1 pass in 100 (47 reached the newer prices), tuned 0 (68 reached them), good 100. The pass mark alone, on the newer
  prices, passed the worthless in 4.
- **How good is good.** With a fall of 3% and 0.24% a day back, the good idea passed in 82 of 100; with 2%, in 27. So on
  currencies a weaker real effect is often missed. The maintainer should know that before reading BBRSI's verdict.
- **Time.** The tuned 100 sets took 125 s on 8 processors, without the record: they get a shard of their own, and CI stops a shard at 8
  minutes. Track D writes the shard's time in its PR.
- **The counts need both words.** Nine of `invent`'s own random shares give 18.5 and 53.2 trades: `plan.md`'s 25 and 66 hold for
  prices that move 0.5% a day with no rise on average.
- **Assumed** — the bank's data address `https://data-api.ecb.europa.eu/service/data/EXR/D.USD+JPY+….EUR.SP00.A`, with
  `startPeriod`, `endPeriod`, `format=csvdata`, and columns `CURRENCY`, `TIME_PERIOD`, `OBS_VALUE`, and no account: from memory; the bank's
  help pages answered 503 on 2 Jan 2027 | not run: the maintainer, before Track C (H17.4).
- **Assumed** — the service answers Python's own `User-Agent`, and has the rate of 31 December by the day after | not run: the maintainer's download (H17.1).
- **Assumed** — the closing days are those of the bank's T2 page, read on 2 Jan 2027, taken to hold for every year from 2016 | not
  run: the maintainer's download shows it (H17.1).
- **Terms.** The bank's site lets its information be used freely when it is named as the source; nothing was found on automatic downloads.
- **Provisional.** Written with Day 16's spec, before Day 16's code. The spec-auditor reads it at its start.
- **Takes up** H16.2 (the market's dates, cost and count: C17.3–C17.7) and finding 4 of #222.
- **Hand-off** H17.1 → the maintainer, after this Day closes, in this order: settle H16.1; read the words of BBRSI's card (H17.3); run `rates` and
  read its report; run the card from `propose` to `final`. No agent sees the rates. It is no criterion of this Day.
- **Hand-off** H17.2 → the maintainer, after BBRSI's verdict: whether the trend idea is tried on currencies. If yes, a later Day gives it planted
  ideas there, and it gets half the limit for luck.
- **Hand-off** H17.3 → the maintainer, before `propose`: the reason on BBRSI's card for the currencies is a draft; the words are theirs.
- **Hand-off** H17.4 → the maintainer, before Track C: open the bank's data address once in a browser, for one currency and the two weeks around
  an Easter, and say whether the address answers without an account, what the header line is, and whether Good Friday has a row and
  what stands in its rate. No rate needs to be pasted.
- **Defect** D17.1 — found: auditor · at: audit · cause: spec · made: Day 17 · catchable: self · the prices were tried from 100.00 and the spec says 10,000.00, so C17.1's two lines and three counts of the Notes were another generator's; fixed before the spec's PR.
- **Defect** D17.2 — found: auditor · at: audit · cause: spec · made: Day 17 · catchable: auditor · the rare cheat of Day 16 never trades on random currencies, so C17.19 could not be met; fixed before the spec's PR.
- **Defect** D17.3 — found: auditor · at: audit · cause: spec · made: Day 17 · catchable: auditor · Track B needed Track C's calendar in `check`, and two Red today lines named another failure; fixed before the spec's PR.
- **Defect** D17.4 — found: auditor · at: audit · cause: spec · made: Day 17 · catchable: auditor · three criteria in force were changed with no `Replaces:` line, and no recorded break was named; fixed before the spec's PR.
- **Defect** D17.5 — found: auditor · at: audit · cause: spec · made: Day 17 · catchable: auditor · five places of the shares' values were missing from the table, the cost of `app test` among them, and four test files read names it seemed to remove; fixed before the spec's PR.
- **Defect** D17.6 — found: auditor · at: recheck · cause: spec · made: Day 17 · catchable: auditor · C17.6, C17.9 and C17.15 each named a test that passes before its track's code; fixed before the spec's PR.
- **Defect** D17.7 — found: auditor · at: recheck · cause: spec · made: Day 17 · catchable: auditor · the seed the first fix gave the rare cheat is refused by today's check in the final test, so C17.19 would not have seen its break; now seed 5031; fixed before the spec's PR.
