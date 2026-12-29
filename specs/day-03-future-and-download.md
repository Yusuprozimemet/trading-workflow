# Day 03 — The check for a future price, and the download

**Phase:** 0 · **Depends on:** Day 2 · **Expected PRs:** 4

## Goal
A strategy that uses a later price is refused with the reason, and a script downloads real prices
into a folder outside the repository and reports their gaps; the script is tested against a made-up
price source only.

## In scope
- `app/future.py`: `uses_the_future`. `planted/tomorrow.py`: a strategy that cheats.
- `app/download.py`, `app/shares.py` (the twenty symbols). `app/__main__.py`: the commands `future`
  and `download`.

## Out of scope
- Running the download on Alpaca: the maintainer's, after this Day (`plan.md`, rule 5). No test and
  no session of the driver contacts Alpaca or reads the key.
- The other planted cheats and the refusal inside the idea workflow — Days 5 and 6.
- The daily run that downloads the whole history again — Phase 3.

## Tracks

| Track | Owner | Work |
|---|---|---|
| A | | the check for a future price: C03.1–C03.4 |
| B | | the download: C03.5–C03.13 |

## The check, exactly

`uses_the_future(strategy, prices, settings=None)` gives `None`, or the reason as a text. It takes
the days numbered 31, 428, 825 and so on, every 397th, and the last day but one. For each such day
it works out the decisions twice more: with every close after that day doubled, and with every
close after that day halved. If a buy or a sell decision on that day or an earlier one differs from
the decision on the prices as they are, the strategy used the future. The reason names the earliest
such day, and on that day the first share:

`used the future: the decision to buy S04 on 2016-02-15 changes when later prices are doubled`

It goes through those days from the earliest, for each first doubled and then halved, and stops at
the first difference: the reason names the earliest day whose decision differs, on that day the
first share in the order of the files, and `buy` before `sell`.

Every 397th day: few enough to be quick, since Day 6 runs the check hundreds of times, and not a
multiple of five, so the days fall on every weekday.

## The download, exactly

`python -m app download --key <file> --out <folder> --end 2026-12-31 [--feed iex|sip]`

Two more options are for tests: `--url`, the address to ask in place of Alpaca's, and `--shares`,
the symbols to ask for in place of the twenty.

- It asks `https://data.alpaca.markets/v2/stocks/bars` with `symbols`, the shares with commas
  between them, `timeframe=1Day`,
  `start=2016-01-01T00:00:00Z`, `end=<end>T23:59:59Z`, `adjustment=all`, `limit=10000`, and `feed`
  only when given. The key file is JSON, `{"key_id": "...", "secret": "..."}`, sent as the headers
  `APCA-API-KEY-ID` and `APCA-API-SECRET-KEY`. While the answer holds a `next_page_token`, it asks
  again with `page_token`. An answer is JSON:
  `{"bars": {"KO": [{"t": "2016-01-04T05:00:00Z", "c": 42.4}]}, "next_page_token": null}`.
- A bar's day is the first ten characters of its `t`; its close is its `c`, rounded to the cent.
- Nothing is written until every page has arrived. Then the twenty files of Day 1 are written, the
  set is checked as Day 1 checks it, and `download-report.txt` is written beside them:

```
asked: 20 shares, 2016-01-01 to 2026-12-31, corrected for splits, dividends and spin-offs (all), feed: Alpaca's choice
KO: 2766 days, 2016-01-04 to 2026-12-31
...
no gaps
```

- The numbers above are examples. The last line is `no gaps`, or the problems, one a line. The command prints the report and exits
  0 only with `no gaps`.
- A price source is a function that takes the shares, the first and the last day and gives rows of
  share, day and close. Alpaca is one; `download(..., source=...)` takes another.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [ ] C03.1 **new** — `planted/tomorrow.py` buys when the next day's close is higher and
      sells when it is lower. On the invented prices of seed 1, `uses_the_future` gives a reason
      that starts with `used the future: the decision to `, names one of `S01` to `S20`, and names
      2016-02-15, the 31st day. Red today: there is no `app/future.py`.
      Test: `FutureTest.test_tomorrows_price_is_caught`
      Plan: P29 "the idea used the future and is refused"; P16 "a future price"
- [ ] C03.2 **new** — `uses_the_future` gives `None` for `strategies/bbrsi.py` and for
      `tests/strategies/listed.py` on the invented prices of seed 1, both kinds. Red today: there is
      no `uses_the_future`.
      Test: `FutureTest.test_honest_strategies_pass`
      Plan: P29 "Run the test again with every price after a day changed"
- [ ] C03.3 **new** — A strategy written in the test, which buys on a Friday when the next Monday's
      close is higher and decides nothing on the other days, is caught. A strategy that buys when the
      close is under the last close of the whole prices is caught, and its reason names a day on or
      before the 31st.
      Red today: there is no `uses_the_future`.
      Test: `FutureTest.test_one_weekday_only` and `FutureTest.test_last_close_of_all`
      Plan: P29 "If a decision made on or before that day changes too"
- [ ] C03.4 **new** — `python -m app future planted/tomorrow.py --prices <folder>` prints
      the reason and exits 1; for `strategies/bbrsi.py` it prints `no future price used` and exits
      0. Red today: `app` knows no `future`.
      Test: `CommandTest.test_future`
      Plan: P44 "the planted cheating idea must be refused"
- [ ] C03.5 **new** — Against a made-up Alpaca on `127.0.0.1` that gives three shares in three
      pages, `download` with `--url` and those three as `--shares` asks with the query and the two headers given above, the third request
      carrying the second answer's `page_token`; it writes the three files, each day once and oldest
      first, a close of `42.404` as `42.40` and of `42.405` as `42.41`. Red today: there is no
      `app/download.py`.
      Test: `DownloadTest.test_pages_and_query` and `DownloadTest.test_cents`
      Plan: P22 "its setting `all`; the default corrects nothing), downloaded by a script"
- [ ] C03.6 **new** — The report of that download has the `asked:` line, a line a share with its
      number of days and its first and last day, and `no gaps`; the command exits 0. With one day
      left out of one share by the made-up source, the last lines are the problems of Day 1's check
      and the command exits 1. Red today: there is no `download`.
      Test: `DownloadTest.test_report_no_gaps` and `DownloadTest.test_report_names_a_gap`
      Plan: P16 "a missing day"
- [ ] C03.7 **new** — `download` refuses an `--out` folder inside the repository with
      `<folder> is inside the repository: real prices stay outside it`, and a key file inside it
      with `<file> is inside the repository: the key stays outside it`; it asks nothing of the
      source in either case. A path that reaches into the repository through `..` is refused the
      same. Red today: there is no `download`.
      Test: `DownloadTest.test_refuses_a_folder_in_the_repository` and
      `DownloadTest.test_refuses_a_key_in_the_repository`
      Plan: P23 "Prices and the key sit in a folder outside the repository"; P12 "stay on this computer"
- [ ] C03.8 **new** — When the made-up Alpaca answers 403, the command prints
      `Alpaca answered 403` and exits 1; neither what it prints nor any file it writes holds the
      key's `key_id` or `secret`. Red today: there is no `download`.
      Test: `DownloadTest.test_the_key_is_never_printed`
      Plan: P12 "the key"
- [ ] C03.9 **new** — When the third page fails, the folder holds what it held before: files of an
      earlier download are unchanged, byte for byte, and no report is written. Red today: there is
      no `download`.
      Test: `DownloadTest.test_a_failed_download_changes_nothing`
      Plan: P46 "Prices are saved once"
- [ ] C03.10 **new** — A share the source gives no price for is a problem,
      `GM: no prices`, and the command exits 1. Red today: there is no `download`.
      Test: `DownloadTest.test_a_share_with_no_prices`
      Plan: P17 "its report shows no gaps"
- [ ] C03.11 **new** — `download` with a source written in the test, a function that gives rows for
      two shares, writes the same files and report as it would from Alpaca's answer, and asks
      nothing of any address. Red today: there is no `download`.
      Test: `DownloadTest.test_another_source`
      Plan: P46 "another source can be put in its place"
- [ ] C03.12 **new** — `app/shares.py` lists the twenty symbols, in `plan.md`'s order of pairs: KO,
      PEP, V, MA, HD, LOW, UPS, FDX, XOM, CVX, GM, F, JPM, BAC, VZ, T, UNP, CSX, LMT, NOC; without
      `--shares` the download asks for exactly these. Red today: there is no `app/shares.py`.
      Test: `DownloadTest.test_the_twenty_shares`
      Plan: P28 "twenty US shares"
- [ ] C03.13 **hold** — No file under `app/` or `strategies/` names an address other than
      `data.alpaca.markets` and `127.0.0.1`, or holds `/orders` or `paper-api`. To break: put
      `https://paper-api.alpaca.markets/v2/orders` into `app/download.py`, which the test must
      find; and put the word `borders` into a comment, which it must not.
      Test: `NoOrdersTest.test_no_order_address`
      Plan: P10 "No orders, not even practice orders at a broker"

## Verify
```bash
python -m unittest discover -s tests
python -m app invent --seed 1 --kind random --out invented-1
python -m app future strategies/bbrsi.py --prices invented-1
```

## Notes
- **Assumed** — Alpaca's bars: the query's names, `adjustment` taking `all`, `limit` up to 10,000,
  `next_page_token` in the answer and the bar's `t` and `c`: read on 29 Dec 2026 from Alpaca's own
  description of its API (`alpacahq/alpaca-docs`, `oas/data/openapi.yaml`). not run: the
  maintainer, at the first download.
- **Assumed** — the two header names, and that a daily bar's `t` starts with its market day: from
  memory of Alpaca's documents, not read again. not run: the maintainer, at the first download.
- **Known limit:** the check looks at about eight days of the prices. A file that uses a later
  price only on days between them, and in none of the decisions up to them, is not caught.
- `plan.md` leaves open which prices the free plan gives. The report's first line names the feed
  that was asked for, so the first download settles it.
- C03.13 starts as a hold: it is true before Track B, since no address is there yet. It is broken
  both ways in Track B's PR.
- **Hand-off** H03.1 → the maintainer: after this Day, run the download once, read its report, and
  look at AT&T in April 2022 and FedEx in June 2026 (`plan.md`, "Not checked"). Phase 0 is done
  when the report says `no gaps`. Day 4 does not wait for it; the BBRSI run after Day 6 does.
- **Hand-off** H03.2 → Phase 3 (the daily run): download the whole history again each day, never
  only the last day (`plan.md`, "What can go wrong").
