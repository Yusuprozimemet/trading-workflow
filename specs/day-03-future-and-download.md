# Day 03 — The check for a future price, and the download

**Phase:** 0 · **Depends on:** Day 2 · **Expected PRs:** 6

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
| 0 | | the test that no order address is named, before any address is: C03.13 |
| A | | the check for a future price: C03.1–C03.4 |
| B | | the download's fetch from Alpaca and its files: C03.5, C03.8, C03.9, C03.12. Starts only after the maintainer has reported H01.4 (Notes). Its `download` refuses nothing, runs no check and writes no report: on an answer other than 200 it prints `Alpaca answered <status>` and exits 1; once every page has arrived it writes the files (none for a share with no rows), prints `downloaded: <n> shares`, n the files written, and exits 0 |
| C | | the download's report, its refusals and another source: C03.6, C03.7, C03.10, C03.11, C03.14. Adds the refusals, Day 1's check, the report and its exit code in place of Track B's `downloaded:` line |

## The check, exactly

`uses_the_future(strategy, prices, settings=None)` gives `None`, or the reason as a text. It takes
the days numbered 31, 428, 825 and so on, every 397th, and the last day but one. For each such day
it works out the decisions twice more: with every close after that day doubled, and with every
close after that day halved. If a buy or a sell decision on that day or an earlier one differs from
the decision on the prices as they are, the strategy used the future. The reason names the earliest
such day, and on that day the first share:

`used the future: the decision to buy S01 on 2016-02-15 changes when later prices are doubled`

It goes through those days from the earliest, for each first doubled and then halved, and stops at
the first difference: the reason names the earliest day whose decision differs, on that day the
first share in the order of the files, and `buy` before `sell`.

Every 397th day: few enough to be quick, since Day 6 runs the check hundreds of times, and not a
multiple of five, so the days fall on every weekday. On the invented prices that is eight days,
2016-02-15 (a Monday) to 2026-10-09, and the last day but one, 2026-12-30: nine in all; one check of BBRSI is
19 runs of its decisions (the spec-auditor measured 3.5 s).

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
- A bar's day is the first ten characters of its `t`; its close is its `c`, rounded to the cent
  half up on its decimal text (`Decimal(str(c))` with `ROUND_HALF_UP`): `42.415` is `42.42`.
- Before it reads the key file or asks anything, it refuses, prints one line and exits 1:
  an `--out` folder or a key file inside the repository (the folder that holds `app/`, paths
  resolved, `..` followed, compared with `os.path.normcase` so that case does not matter on
  Windows), and an `--end` that is not before today (`--end <day> has not passed yet: download
  after it`).
- An answer other than 200 is `Alpaca answered <status>` (`Alpaca answered 403`,
  `Alpaca answered 500`), printed, exit 1; the text never holds the key.
- Nothing is written until every page has arrived. Then the twenty files of Day 1 are written, the
  set is checked as Day 1 checks it, and `download-report.txt` is written beside them:

```
asked: 20 shares, 2016-01-01 to 2026-12-31, corrected for splits, dividends and spin-offs (all), feed: Alpaca's choice
KO: 2766 days, 2016-01-04 to 2026-12-31
...
no gaps
```

- The numbers above are examples. The share lines come in the order of the shares asked. With
  `--feed`, the first line ends `feed: iex` or `feed: sip`. The last line is `no gaps`, or the
  problems, one a line. The command prints the report and exits 0 only with `no gaps`.
- A share the source gives no price for gets no file, and its problem is `GM: no prices`
  (for GM), beside the problems Day 1's check finds in the files written.
- A price source is a function `source(shares, first, last)` that gives rows of share, day and
  close. `download(out, end, source, shares=app.shares.TWENTY)` (`app.prices.SHARES` stays the invented S01 to S20) writes the files and the report and returns
  the report's lines; `alpaca(key_file, url=None, feed=None)` makes Alpaca's source, and only it
  reads the key file. With another source no key is read or needed.

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").
- [x] C03.1 **new** — `planted/tomorrow.py` buys when the next day's close is higher and
      sells when it is lower. On the invented prices of seed 1, `uses_the_future` gives exactly
      `used the future: the decision to buy S01 on 2016-02-15 changes when later prices are doubled`,
      both kinds. A strategy written in the test that sells when the next close is lower and
      decides no buys gets a reason naming `sell`, 2016-02-15 and `doubled`; one that buys when the
      next close is under 0.6 times the close gets
      `used the future: the decision to buy S01 on 2016-02-15 changes when later prices are halved`.
      Red today: there is no `app/future.py`.
      Test: `FutureTest.test_tomorrows_price_is_caught` and `FutureTest.test_the_order_of_the_reason`
      Plan: P29 "the idea used the future and is refused"; P16 "a future price"
      Evidence: `FutureTest.test_tomorrows_price_is_caught` and `FutureTest.test_the_order_of_the_reason` (#24), seen red first on `87552b5`'s code.
      broken: C03.1 the last day but one is not checked → AssertionError: 'used the future: the decision to buy S02 on 2016-02-12 changes when the prices after 2016-02-15 are taken away' != 'used the future: the decision to buy S01 on 2026-12-30 changes when later prices are doubled'
      broken: C03.1 halved before doubled → AssertionError: 'used the future: the decision to buy S12 on 2016-02-15 changes when later prices are halved' != 'used the future: the decision to buy S01 on 2016-02-15 changes when later prices are doubled'
      broken: C03.1 sell before buy → AssertionError: 'used the future: the decision to sell S01 on 2016-02-15 changes when later prices are doubled' != 'used the future: the decision to buy S01 on 2016-02-15 changes when later prices are doubled'
      broken: C03.1 the settings given are ignored → AssertionError: None != 'used the future: the decision to buy S01 on 2016-02-15 changes when later prices are doubled'
- [x] C03.2 **new** — `uses_the_future` gives `None` for `strategies/bbrsi.py` and for
      `tests/strategies/listed.py` on the invented prices of seed 1, both kinds. Red today: there is
      no `uses_the_future`.
      Test: `FutureTest.test_honest_strategies_pass`
      Plan: P29 "Run the test again with every price after a day changed"
      Evidence: `FutureTest.test_honest_strategies_pass` (#24), seen red first on `87552b5`'s code.
      broken: C03.2 the checked day's own close is changed → AssertionError: 'used the future: the decision to sell S01 on 2016-02-15 changes when later prices are doubled' is not None
      broken: C03.2 the buy gets the closes themselves → AssertionError: False is not true : the prices were changed
- [x] C03.3 **new** — A strategy written in the test, which buys on a Friday when the next Monday's
      close is higher and decides nothing on the other days, is caught. A strategy that buys when the
      close is under the last close of the whole prices is caught, and its reason names a day on or
      before the 31st.
      Red today: there is no `uses_the_future`.
      Test: `FutureTest.test_one_weekday_only` and `FutureTest.test_last_close_of_all`
      Plan: P29 "If a decision made on or before that day changes too"
      Evidence: `FutureTest.test_one_weekday_only` and `FutureTest.test_last_close_of_all` (#24), seen red first on `87552b5`'s code.
      broken: C03.3 the latest differing day is named → AssertionError: 'used the future: the decision to buy S03 on 2016-02-15 changes when later prices are doubled' != 'used the future: the decision to buy S03 on 2016-01-04 changes when later prices are doubled'
- [x] C03.4 **new** — `python -m app future planted/tomorrow.py --prices <folder>` prints
      the reason and exits 1; for `strategies/bbrsi.py` it prints `no future price used` and exits
      0. Red today: `app` knows no `future`.
      Test: `CommandTest.test_future`
      Plan: P44 "the planted cheating idea must be refused"
      Evidence: `CommandTest.test_future` (#24), seen red first on `87552b5`'s code.
      broken: C03.4 the command passes a cheat → AssertionError: 'None\n' != 'no future price used\n'
      broken: C03.4 a refused folder is not caught → AssertionError: '' != 'nothing-here: no prices\n'
- [x] C03.5 **new** — Against a made-up Alpaca on `127.0.0.1` that gives three shares in three
      pages, `download` with `--url` and those three as `--shares` asks with the query and the two headers given above, the third request
      carrying the second answer's `page_token`; it writes the three files, each day once and oldest
      first, a close of `42.404` as `42.40` and of `42.415` as `42.42`. Red today: there is no
      `app/download.py`.
      Test: `DownloadTest.test_pages_and_query` and `DownloadTest.test_cents`
      Plan: P22 "its setting `all`; the default corrects nothing), downloaded by a script"
      Evidence: `DownloadTest.test_pages_and_query` and `DownloadTest.test_cents` (#28), seen red first on `22a4ea2`'s code.
      broken: C03.5 the next page asked without its token → AssertionError: None != ['TOKEN-ONE'] : page_token
      broken: C03.5 the prices not corrected → AssertionError: Lists differ: ['raw'] != ['all']
      broken: C03.5 the close rounded on the float → AssertionError: b'day,close\n2016-01-04,42.40\n2016-01-05,42.41\n2016-01-06,42.42\n' != b'day,close\n2016-01-04,42.40\n2016-01-05,42.42\n2016-01-06,42.43\n' : KO.csv
      broken: C03.5 half even in place of half up → AssertionError: b'day,close\n2016-01-04,42.40\n2016-01-05,42.42\n2016-01-06,42.42\n' != b'day,close\n2016-01-04,42.40\n2016-01-05,42.42\n2016-01-06,42.43\n' : KO.csv
- [x] C03.6 **new** — The report of that download has the `asked:` line, a line a share with its
      number of days and its first and last day, and `no gaps`; the command exits 0. With one day
      left out of one share by the made-up source, the last lines are the problems of Day 1's check
      and the command exits 1. Red today: Track B's `download` writes no report and prints
      `downloaded: 3 shares`.
      Test: `DownloadTest.test_report_no_gaps` and `DownloadTest.test_report_names_a_gap`
      Plan: P16 "a missing day"
      Evidence: `DownloadTest.test_report_no_gaps` and `DownloadTest.test_report_names_a_gap` (#31), seen red first on `15b7e61`'s code.
      broken: C03.6 the report ignores Day 1's check → AssertionError: line 4 reads 'no gaps', not 'PEP: 2016-01-05 is missing'
      broken: C03.6 exit 0 on a problem → AssertionError: 0 != 1 : exit code
      broken: C03.6 the report saved under another name → AssertionError: Lists differ: ['KO.csv', 'report.txt'] != ['KO.csv', 'download-report.txt']
- [x] C03.7 **new** — `download` refuses an `--out` folder inside the repository with
      `<folder> is inside the repository: real prices stay outside it`, and a key file inside it
      with `<file> is inside the repository: the key stays outside it`; it asks nothing of the
      source in either case. A path that reaches into the repository through `..` is refused the
      same. In these tests the made-up Alpaca answers 500 to every request, so that no code writes
      into the repository. The key test gives a key path inside the repository that does not exist, so nothing is
      written there. Red today: Track B's `download` refuses nothing: for the folder it asks the
      made-up Alpaca and prints `Alpaca answered 500`; for the key it reads the missing file and
      fails with `FileNotFoundError`.
      Test: `DownloadTest.test_refuses_a_folder_in_the_repository` and
      `DownloadTest.test_refuses_a_key_in_the_repository`
      Plan: P23 "Prices and the key sit in a folder outside the repository"; P12 "stay on this computer"
      Evidence: `DownloadTest.test_refuses_a_folder_in_the_repository` and `DownloadTest.test_refuses_a_key_in_the_repository` (#31), seen red first on `15b7e61`'s code.
      broken: C03.7 the folder not refused → AssertionError: line 1 reads 'Alpaca answered 500', not 'refused-prices is inside the repository: real prices stay outside it'
      broken: C03.7 .. not followed → AssertionError: 1 != 0 : requests of the .. path
      broken: C03.7 the repository's own folder not refused → AssertionError: False is not true : the repository's own folder is not refused
      broken: C03.7 the key not refused → AssertionError: the key file was read: FileNotFoundError
- [x] C03.8 **new** — When the made-up Alpaca answers 403, the command prints
      `Alpaca answered 403` and exits 1, and what it prints holds neither the key's `key_id` nor its
      `secret`; after a download that succeeds, no file it wrote and nothing it printed holds them
      either. Red today: there is no `download`.
      Test: `DownloadTest.test_the_key_is_never_printed`
      Plan: P12 "the key"
      Evidence: `DownloadTest.test_the_key_is_never_printed` (#28), seen red first on `22a4ea2`'s code.
      broken: C03.8 the key printed → AssertionError: True is not false : the key_id is printed
- [x] C03.9 **new** — When the made-up Alpaca answers 500 to the third page, it has received the
      requests for pages one, two and three, the command prints `Alpaca answered 500` and exits 1,
      and the folder holds what it held before: files of an earlier download are unchanged, byte
      for byte, and no report is written. The test fails on `invalid choice: 'download'` first, as
      `tests/test_tester.py` does for `test`. Red today: `app` knows no `download`, so the made-up
      Alpaca receives no request.
      Test: `DownloadTest.test_a_failed_download_changes_nothing`
      Plan: P46 "Prices are saved once"
      Evidence: `DownloadTest.test_a_failed_download_changes_nothing` (#28), seen red first on `22a4ea2`'s code.
      broken: C03.9 a file written before every page has arrived → AssertionError: b'x' != b'day,close\n2015-12-31,40.00\n' : KO.csv
- [x] C03.10 **new** — A share the source gives no price for gets no file, the report's problems
      are exactly `GM: no prices`, and the command exits 1. Red today: Track B's `download` writes
      no report and exits 0.
      Test: `DownloadTest.test_a_share_with_no_prices`
      Plan: P17 "its report shows no gaps"
      Evidence: `DownloadTest.test_a_share_with_no_prices` (#31), seen red first on `15b7e61`'s code.
      broken: C03.10 a share with no prices not named → AssertionError: line 3 reads 'no gaps', not 'GM: no prices'
      broken: C03.10 the folder checked with no file written → AssertionError: 3 != 2 : number of lines
- [x] C03.11 **new** — `download` with a source written in the test, a function that gives rows for
      two shares, writes the same files and report as it would from Alpaca's answer, and asks
      nothing of any address. Red today: Track B's `download` writes no report.
      Test: `DownloadTest.test_another_source`
      Plan: P46 "another source can be put in its place"
      Evidence: `DownloadTest.test_another_source` (#31), seen red first on `15b7e61`'s code.
      broken: C03.11 the source asked to the wrong end → AssertionError: False is not true : the source's arguments
- [x] C03.12 **new** — `app/shares.py` lists the twenty symbols, in `plan.md`'s order of pairs: KO,
      PEP, V, MA, HD, LOW, UPS, FDX, XOM, CVX, GM, F, JPM, BAC, VZ, T, UNP, CSX, LMT, NOC; without
      `--shares` the download asks for exactly these. Red today: there is no `app/shares.py`.
      Test: `DownloadTest.test_the_twenty_shares`
      Plan: P28 "twenty US shares"
      Evidence: `DownloadTest.test_the_twenty_shares` (#28), seen red first on `22a4ea2`'s code.
      broken: C03.12 the first pair swapped → AssertionError: 'PEP,KO,V,MA,HD,LOW,UPS,FDX,XOM,CVX,GM,F,JPM,BAC,VZ,T,UNP,CSX,LMT,NOC' != 'KO,PEP,V,MA,HD,LOW,UPS,FDX,XOM,CVX,GM,F,JPM,BAC,VZ,T,UNP,CSX,LMT,NOC'
- [x] C03.13 **hold** — No file under `app/` or `strategies/` names an address other than
      `data.alpaca.markets` and `127.0.0.1`, or holds `/orders` or `paper-api`; the test's failure
      names the file by its path from the repository, as `app/__main__.py`. The word `borders` is
      not an order address: a case inside the test gives the test's own search a comment holding
      it and expects nothing found. To break, once: put
      `https://paper-api.alpaca.markets/v2/orders` into `app/__main__.py` as a comment on its first line, the find `import argparse` and the
      replacement `import argparse  # https://paper-api.alpaca.markets/v2/orders`. No track edits
      that line.
      Test: `NoOrdersTest.test_no_order_address` and `NoOrdersTest.test_borders_is_not_an_order`
      Plan: P10 "No orders, not even practice orders at a broker"
      Evidence: `NoOrdersTest.test_no_order_address` and `NoOrdersTest.test_borders_is_not_an_order` (#23), green on `main` before and after every track: a hold, so its proof is the break below.
      broken: C03.13 an order address in the app → AssertionError: app/__main__.py: holds /orders
- [x] C03.14 **new** — `download` with an `--end` of today or later (the test uses `2999-12-31`)
      prints `--end 2999-12-31 has not passed yet: download after it`, exits 1, reads no key file
      and asks nothing of the made-up Alpaca, which answers 500 to every request. Red today: Track B's
      `download` asks it and prints `Alpaca answered 500`.
      "Today" is the computer's local date; when two refusals apply, the first in "The download,
      exactly" is printed.
      Test: `DownloadTest.test_an_end_not_yet_passed`
      Plan: P31 "so the download comes after that day"
      Evidence: `DownloadTest.test_an_end_not_yet_passed` (#31), seen red first on `15b7e61`'s code.
      broken: C03.14 an end of today allowed → AssertionError: None != '--end 2026-12-30 has not passed yet: download after it' : the end of today
      broken: C03.14 the key read before the refusals → AssertionError: the key file was read: FileNotFoundError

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
- **Assumed** — the two header names, and that a daily bar's `t` starts with its market day: read
  on 30 Dec 2026 by the spec-auditor in the same file (`APCA-API-KEY-ID`, `APCA-API-SECRET-KEY`; a
  daily bar's example `t` is `2022-02-28T05:00:00Z`). That file describes `all` as splits and
  dividends only; spin-offs are `plan.md`'s claim, already under its "Not checked". not run: the
  maintainer, at the first download.
- **Known limit:** the check looks at nine days of the prices. A file that uses a later
  price only on days between them, and in none of the decisions up to them, is not caught.
- `plan.md` leaves open which prices the free plan gives. The report's first line names the feed
  that was asked for, so the first download settles it.
- C03.13 starts as a hold: it is true before Track B, since no address is there yet. Its test
  lands in Track 0, broken once there in `app/__main__.py`; `borders` is a case of the test, not a
  break, since `break.py` records only a break the check sees.
- Day 1's 24 recorded breaks (`specs/breaks/day-01.json`) each find a text that occurs once, and
  every closed Day is replayed on `main`: no track repeats C01.6's line `            print(problem)`
  in `app/__main__.py`, and no track edits a line of `app/prices.py` a break finds. New tests
  import `app.future`, `app.download` and `app.shares` inside their methods, as
  `tests/test_prices.py` does, so that `track-red.py` sees each red and not "a test module did
  not load".
- **Gate** before Track B: H01.1 and H01.4 (Day 1) are the maintainer's and still unreported: the
  deny rule, in the maintainer's own settings, for the folder of real prices and the key "before
  Day 3 writes the download"; the hour on a ready-made tester; the look at the Alpaca account's
  terms; and one run of `test_prices.py` on Windows. Track B starts once the maintainer has said
  whether each was done or dropped; nothing in the repository can check the deny rule.
- **The gate is open** — the maintainer's answers to #25, 30 Dec 2026, which settle H01.1 and H01.4:
  the deny rule is **done** (a folder outside the repository for the real prices and the key, and a
  `Read` deny rule for it in the maintainer's own Claude settings; it stops the Read tool, and a
  script a session runs could still open the files); the hour on a ready-made tester is
  **dropped**, since Day 2 built the tester; `test_prices.py` on Windows is **done** (at 7ea5112,
  Python 3.12.10: `Ran 22 tests`, `OK`), so C01.4's no-`\r` half is seen there too; the look at the
  Alpaca account is **done in part**: the account is on the free "Basic" plan. Track B may start.
- **Hand-off** H03.4 → the maintainer, before the first real download: read the terms that govern
  the Basic plan. Section 2(b) of Alpaca's market data agreement (19 Oct 2026) leaves "Basic" data
  that comes with a brokerage account to the brokerage agreements, which nobody has read yet.
- H01.2 (Day 1) is settled by C03.14: `download` itself refuses an `--end` that has not passed.
- **Defect** D03.1 — found: auditor · at: audit · cause: spec · made: Day 03 · catchable: auditor ·
  C03.9's every half said nothing happens, so it passed whole on code with no `download`; it now
  asks for the three requests, `Alpaca answered 500` and exit 1, and fails on `invalid choice`.
- **Defect** D03.2 — found: auditor · at: audit · cause: spec · made: Day 03 · catchable: auditor ·
  H01.2 (who refuses an `--end` not yet passed) was handed to this spec and not decided; C03.14.
- **Defect** D03.3 — found: auditor · at: audit · cause: spec · made: Day 03 · catchable: auditor ·
  H01.1 and H01.4 (the deny rule before the download, the hour, the terms, the Windows run) were
  not named; now a gate before Track B.
- **Defect** D03.4 — found: auditor · at: audit · cause: spec · made: Day 03 · catchable: auditor ·
  the sample reason named S04 where the spec's own order rules give S01 on seed 1, and no
  criterion checked those rules; C03.1 now asserts the whole line, a `sell` and a `halved` case.
- **Defect** D03.5 — found: auditor · at: audit · cause: spec · made: Day 03 · catchable: auditor ·
  the cents case `42.405` gives `42.41` under every rounding; the method is named and the case is
  `42.415`.
- **Defect** D03.6 — found: auditor · at: audit · cause: spec · made: Day 03 · catchable: auditor ·
  C03.8's "no file it writes" checked nothing on a 403, where nothing is written; it now reads the
  files of a download that succeeds.
- **Defect** D03.7 — found: auditor · at: audit · cause: spec · made: Day 03 · catchable: auditor ·
  C03.10 did not say whether GM.csv is written, and a header-only file gives a line a day from
  Day 1's check; no file is written.
- **Defect** D03.8 — found: auditor · at: audit · cause: spec · made: Day 03 · catchable: auditor ·
  C03.13's `borders` half could not be a break (`break.py` records only a break the check sees),
  and the hold's test sat in Track B, not a Track 0.
- **Defect** D03.9 — found: auditor · at: audit · cause: spec · made: Day 03 · catchable: auditor ·
  Day 2's note on Day 1's recorded breaks (`print(problem)`, `app/prices.py`, imports inside the
  methods) was not carried to Day 3, whose tracks also edit `app/__main__.py`.
- **Defect** D03.10 — found: auditor · at: audit · cause: spec · made: Day 03 · catchable: auditor ·
  not defined: the `asked:` line's feed with `--feed`, the order of the share lines, what "the
  repository" is, whether a key is read with another source, `download`'s parameters, and what a
  failure other than 403 prints.
- **Defect** D03.11 — found: auditor · at: audit · cause: spec · made: Day 03 · catchable: auditor ·
  Track B held 9 criteria and a made-up server, likely over 400 lines; split into B and C, and
  the hold given a Track 0 (6 PRs, from 4). "About eight days" is nine.
- **Defect** D03.12 — found: auditor · at: audit · cause: spec · made: Day 03 · catchable: auditor ·
  the recheck: this spec change's own split left Track C's Red today lines stale (Track B's
  `download` exists by then), did not say which track writes the report, let C03.7's red run write
  into the repository, counted the checked days as ten, named the twenty `SHARES` beside Day 1's,
  gave C03.13's break no find line, and
  (second recheck) gave C03.7's key test the folder test's red and Track B's row no failure line.
- **Defect** D03.13 — found: driver reviewer · at: spec-change PR · cause: spec · made: Day 03 ·
  catchable: spec-change PR · this spec change added C03.14 but left Day 3's row in
  `specs/README.md`'s table of Days at 13 criteria; no gate reads that table. Now 14.
- **Hand-off** H03.3 → Day 6's spec-auditor (beside H02.2): one check of BBRSI took 3.5 s on the
  spec-auditor's machine, so hundreds of checks are minutes.
- **Hand-off** H03.1 → the maintainer: after this Day, run the download once, read its report, and
  look at AT&T in April 2022 and FedEx in June 2026 (`plan.md`, "Not checked"). Phase 0 is done
  when the report says `no gaps`. Day 4 does not wait for it; the BBRSI run after Day 6 does.
- **Hand-off** H03.2 → Phase 3 (the daily run): download the whole history again each day, never
  only the last day (`plan.md`, "What can go wrong").
- **Defect** D03.14 — found: track-reviewer · at: Track A brief · cause: spec · made: Day 03 · catchable: auditor ·
  C03.3's "on or before the 31st" passes code comparing only the checked day; the test asserts 2016-01-04.
- **Defect** D03.15 — found: track-reviewer · at: Track A brief · cause: spec · made: Day 03 · catchable: auditor ·
  no criterion pins the earliest day before the first share, or before `buy`; a case each added.
- **Defect** D03.16 — found: track-reviewer · at: Track A brief · cause: spec · made: Day 03 · catchable: auditor ·
  no criterion sees the last day but one checked; a buy decided only on 2026-12-30 added.
- **Defect** D03.17 — found: track-reviewer · at: Track A brief · cause: process · made: Day 03 · catchable: track-reviewer ·
  the tomorrow test loaded its file before importing `app.future`, red for another reason.
- **Defect** D03.18 — found: track-reviewer · at: Track A brief · cause: process · made: Day 03 · catchable: track-reviewer ·
  the brief listed nine of the ten recorded finds in `app/__main__.py`.
- **Defect** D03.19 — found: track-reviewer · at: Track A diff · cause: process · made: Day 03 · catchable: track-reviewer ·
  the PR draft's Defect lines had made-up IDs and an `at:` and `cause:` off the lists.
- **Defect** D03.20 — found: track-reviewer · at: Track A diff · cause: process · made: Day 03 · catchable: track-reviewer ·
  no test passed `settings`, as Day 5 will; a strategy cheating only by those given is caught.
- **Defect** D03.21 — found: track-reviewer · at: Track A diff · cause: process · made: Day 03 · catchable: track-reviewer ·
  the closes' copies were untested; a strategy writing zeros must leave the prices as they were.
- **Defect** D03.22 — found: track-reviewer · at: Track A diff · cause: process · made: Day 03 · catchable: track-reviewer ·
  `future`'s refusal of a faulty folder was untested, and a PR claim about it was wrong.
- **Defect** D03.23 — found: track-reviewer · at: Track A diff · cause: implementation · made: Day 03 · catchable: track-reviewer ·
  the command test carried an unrecorded `timeout=300`; removed.
- **Defect** D03.24 — found: track-reviewer · at: Track B brief · cause: process · made: Day 03 · catchable: track-reviewer ·
  the tests' `--end 2026-12-31` is refused from today by Track C's C03.14; they use `2026-06-30`.
- **Defect** D03.25 — found: track-reviewer · at: Track B brief · cause: process · made: Day 03 · catchable: track-reviewer ·
  whole-dict and twenty-name checks shorten to `[N chars]`, `assertNotIn` prints all output; split.
- **Defect** D03.26 — found: track-reviewer · at: Track B brief · cause: process · made: Day 03 · catchable: track-reviewer ·
  test_cents asked GM (C03.10's) and a second run reused `out`: Track C would break them; dropped.
- **Defect** D03.27 — found: track-reviewer · at: Track B brief · cause: process · made: Day 03 · catchable: track-reviewer ·
  `out` was never made a Path, the day key was unnamed, one recorded find was missing from the list.
- **Defect** D03.28 — found: track-reviewer · at: Track B brief · cause: process · made: Day 03 · catchable: track-reviewer ·
  seen-red's `--expect` matches once for five tests; the whole run must end `failures=1, errors=4`.
- **Defect** D03.29 — found: track-reviewer · at: Track B diff · cause: implementation · made: Day 03 · catchable: track-reviewer ·
  untested: half up (no close told it from half even), a status other than 200 not raised by urllib.
- **Defect** D03.30 — found: track-reviewer · at: Track B diff · cause: implementation · made: Day 03 · catchable: track-reviewer ·
  untested: no file for a share with no rows, each day once, rows of a share not asked for.
- **Defect** D03.31 — found: track-reviewer · at: Track B diff · cause: process · made: Day 03 · catchable: track-reviewer ·
  two planned breaks missed their assertions: C03.8's named no `sys`, C03.9's failed on stdout.
- **Defect** D03.32 — found: CI · at: Track B PR · cause: process · made: Day 03 · catchable: self ·
  `app/shares.py` was rewritten after the last `ruff check`: SIM905; a tuple literal, C03.12's break re-recorded.
- **Departure** (Track C): `download` takes a `feed=None` keyword the spec's signature has not: the
  report's first line names the feed, and nothing else carries it to `download` (Track B's hand-off).
- **Departure** (Track C): Day 1's check runs on the folder only when at least one file was written.
  With none it adds `<folder>: no prices`, a path in the report, beside the `<SHARE>: no prices`
  lines that already say it. A share with no prices gets no share line, only that problem.
- **Defect** D03.33 — found: track-reviewer · at: Track C brief · cause: process · made: Day 03 · catchable: track-reviewer ·
  C03.11's test read a report file Track B never writes: an error with a temporary path, not its red.
- **Defect** D03.34 — found: track-reviewer · at: Track C brief · cause: process · made: Day 03 · catchable: track-reviewer ·
  the refusal tests' fakes were not entered: on `main` the request would have hung the red run.
- **Defect** D03.35 — found: track-reviewer · at: Track C brief · cause: process · made: Day 03 · catchable: track-reviewer ·
  the two departures were not marked for the record; the report reused the name `lines`; no `datetime`.
- **Defect** D03.36 — found: review · at: Track C diff · cause: process · made: Day 03 · catchable: track-reviewer ·
  the brief's `..` cases began inside the repository, so a check not following `..` refused them too.
- **Defect** D03.37 — found: track-reviewer · at: Track C diff · cause: implementation · made: Day 03 · catchable: self ·
  two tests grew past the 60-line limit of a function; parts moved into helpers.
- **Defect** D03.38 — found: track-reviewer · at: Track C diff · cause: implementation · made: Day 03 · catchable: track-reviewer ·
  untested: the repository's own folder as `--out`, and a download where no share has a price.
- **Defect** D03.39 — found: track-reviewer · at: Track C diff · cause: process · made: Day 03 · catchable: self ·
  the PR draft said the departures were in the Notes before they were, and a line's length uncounted.
- **The close** (30 Dec 2026): 14 of 14 ticked, 13 `new` each seen red on the `main` its track
  branched from, and the hold C03.13 broken once in Track 0; 29 breaks in `specs/breaks/day-03.json`,
  29 of 29 `broken:` lines agree with it (`break-lines.py`). Verify run at `eab5c02`: on seed 1,
  `strategies/bbrsi.py` prints `no future price used` and exits 0, `planted/tomorrow.py` prints C03.1's
  reason and exits 1. H03.1, H03.2 and H03.4 stay open and are the maintainer's or Phase 3's; H03.3
  waits for Day 6's spec-auditor. The download has not been run on real prices: that is H03.1.
