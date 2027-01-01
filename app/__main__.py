import argparse
import datetime
import json
import pathlib
from decimal import ROUND_HALF_UP, Decimal

import numpy as np

from app import page, planted, planted_pairs, planted_trend
from app.download import SourceError, alpaca, download, refusal
from app.future import uses_the_future
from app.ideas import (
    LAST_OLDER,
    _cut,
    approve,
    final,
    ideas,
    lock,
    propose,
    stop,
    try_older,
)
from app.pairs_judgment import trial as pairs_trial
from app.prices import KINDS, Prices, check, invent, load, save
from app.shares import TWENTY
from app.strategy import load as load_strategy
from app.tester import _money, run
from app.trend_judgment import trial as trend_trial
from app.verdict import (
    FAIL,
    FIRST_LIMIT,
    NOT_ENOUGH,
    PASS,
    above_holding,
    luck,
    verdict,
)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m app")
    commands = parser.add_subparsers(dest="command", required=True)
    make = commands.add_parser(
        "invent", help="write one invented set of prices to a folder"
    )
    make.add_argument("--seed", type=int, required=True)
    make.add_argument("--kind", choices=KINDS, required=True)
    make.add_argument("--out", required=True)
    look = commands.add_parser("check", help="check the prices in a folder")
    look.add_argument("folder")
    test = commands.add_parser(
        "test", help="test a strategy file on the prices in a folder"
    )
    test.add_argument("strategy")
    test.add_argument("--prices", required=True)
    test.add_argument("--out")
    future = commands.add_parser(
        "future", help="check whether a strategy file uses a later price"
    )
    future.add_argument("strategy")
    future.add_argument("--prices", required=True)
    _add_download(commands)
    _add_try_pass_mark(commands)
    _add_idea(commands)
    _add_planted(commands)
    _add_serve(commands)
    args = parser.parse_args(argv)
    if args.command == "test":
        return _test(args)
    if args.command == "future":
        return _future(args)
    if args.command == "download":
        return _download(args)
    if args.command == "try-pass-mark":
        return _try_pass_mark(args)
    if args.command == "idea":
        return _idea(args)
    if args.command == "planted":
        return _planted_command(args)
    if args.command == "serve":
        return _serve(args)
    if args.command == "invent":
        p = invent(args.seed, args.kind)
        save(p, args.out)
        print(f"invented: {len(p.shares)} shares, {len(p.days)} days")
        return 0
    problems = check(args.folder)
    if problems:
        for problem in problems:
            print(problem)
        return 1
    loaded = load(args.folder)
    days = {day for share_days, _ in loaded.values() for day in share_days}
    print(f"no gaps: {len(loaded)} shares, {len(days)} days")
    return 0


def _add_download(commands):
    fetch = commands.add_parser(
        "download",
        help="download real prices from Alpaca into a folder outside the repository",
    )
    fetch.add_argument("--key", required=True)
    fetch.add_argument("--out", required=True)
    fetch.add_argument("--end", required=True, type=datetime.date.fromisoformat)
    fetch.add_argument("--feed", choices=("iex", "sip"))
    fetch.add_argument(
        "--url", help="the address to ask in place of Alpaca's, for tests"
    )
    fetch.add_argument(
        "--shares",
        help="the symbols, with commas between them, in place of the twenty; for tests",
    )


def _add_try_pass_mark(commands):
    trial = commands.add_parser(
        "try-pass-mark",
        help="try the pass mark on 100 worthless and 100 good invented price sets of a kind",
    )
    trial.add_argument("kind", choices=("dip", "pairs", "trend"))
    trial.add_argument("--limit", type=float, default=FIRST_LIMIT)


def _add_planted(commands):
    kind = commands.add_parser(
        "planted",
        help="run the planted ideas of one kind, whose right answers are known, and judge them",
    )
    kind.add_argument("kind", choices=("dip", "pairs", "trend"))


def _add_serve(commands):
    serve = commands.add_parser(
        "serve", help="show every idea of a home on a page on this computer"
    )
    serve.add_argument("--home", required=True)
    serve.add_argument("--port", type=int, default=page.PORT)
    serve.add_argument("--prices")


def _add_idea(commands):
    idea = commands.add_parser(
        "idea", help="the steps of an idea, from its card to its verdict"
    )
    words = idea.add_subparsers(dest="word", required=True)
    listing = words.add_parser(
        "list", help="every idea of the record, with its state and its tries"
    )
    listing.add_argument("--home", required=True)
    word = _idea_word(words, "propose", "record the card of a new idea as proposed")
    word.add_argument("card")
    word = _idea_word(words, "approve", "record that a proposed idea is approved")
    word.add_argument("name")
    word = _idea_word(words, "stop", "record that an idea does nothing more")
    word.add_argument("name")
    word = _idea_word(words, "try", "run an approved idea on the older prices")
    word.add_argument("name")
    word.add_argument("--prices", required=True)
    word.add_argument(
        "--settings",
        action="append",
        default=None,
        type=_setting,
        help="a setting of the try, as <name>=<value>",
    )
    word = _idea_word(words, "lock", "lock one try of an idea")
    word.add_argument("name")
    word.add_argument("--prices", required=True)
    word.add_argument("--try", type=int, dest="try_number")
    word = _idea_word(words, "final", "open the newer prices once for a locked idea")
    word.add_argument("name")
    word.add_argument("--prices", required=True)


def _idea_word(words, name, help_text):
    word = words.add_parser(name, help=help_text)
    word.add_argument("--home", required=True)
    word.add_argument("--today", type=datetime.date.fromisoformat, default=None)
    return word


def _setting(text):
    name, _, value = text.partition("=")
    return (name, json.loads(value))


def _idea(args):
    try:
        lines = _idea_lines(args)
    except ValueError as err:
        print(err)
        return 1
    for line in lines:
        print(line)
    return 0


def _idea_lines(args):
    if args.word == "list":
        return ideas(args.home)
    today = args.today or datetime.date.today()
    if args.word == "propose":
        line = propose(args.home, args.card, today)
    elif args.word == "approve":
        line = approve(args.home, args.name, today)
    elif args.word == "stop":
        line = stop(args.home, args.name, today)
    elif args.word == "try":
        settings = dict(args.settings or [])
        line = try_older(
            args.home, args.name, _folder_prices(args.prices), today, settings
        )
    elif args.word == "lock":
        line = lock(
            args.home,
            args.name,
            _folder_prices(args.prices),
            today,
            try_number=args.try_number,
        )
    else:
        line = final(args.home, args.name, _folder_prices(args.prices), today)
    if line["event"] == "try":
        event = f"try {line['try_number']} {line['outcome']}"
    elif line["event"] == "verdict":
        event = line["verdict"]
    else:
        event = line["event"]
    return [f"{line['idea']}: {event}, line {line['number']} of the record"]


def _planted_command(args):
    if args.kind == "pairs":
        lines, all_right = planted_pairs.judge(*planted_pairs.run_pairs())
    elif args.kind == "trend":
        lines, all_right = planted_trend.judge(*planted_trend.run_trend())
    else:
        lines, all_right = planted.judge(*planted.run_dip())
    for line in lines:
        print(line)
    return 0 if all_right else 1


def _try_pass_mark(args):
    if args.kind == "pairs":
        rows = {
            "worthless": pairs_trial("random", 1000, args.limit),
            "good": pairs_trial("good", 5000, args.limit),
        }
    elif args.kind == "trend":
        rows = {
            "worthless": trend_trial("random", 1000, args.limit),
            "good": trend_trial("trend", 5000, args.limit),
        }
    else:
        root = pathlib.Path(__file__).resolve().parent.parent
        bbrsi = load_strategy(root / "strategies" / "bbrsi.py")
        rows = {
            "worthless": _trial_line("random", 1000, bbrsi, args.limit),
            "good": _trial_line("dip", 5000, bbrsi, args.limit),
        }
    for name, (passed, failed, not_enough, average) in rows.items():
        print(
            f"{name}: pass {passed}, fail {failed}, not enough evidence {not_enough} "
            f"of 100; {average} trades on average"
        )
    worthless, good = rows["worthless"], rows["good"]
    ok = worthless[0] <= 5 and good[0] >= 95 and good[3] >= 30
    return 0 if ok else 1


def _trial_line(kind, first_seed, bbrsi, the_limit):
    """Pass, fail and not enough counts over 100 invented sets, and the average trades."""
    counts = {PASS: 0, FAIL: 0, NOT_ENOUGH: 0}
    total = 0
    for seed in range(first_seed, first_seed + 100):
        prices = invent(seed, kind)
        result = run(bbrsi, prices, first=datetime.date(2024, 11, 1))
        above = above_holding(result, prices)
        got = verdict(
            len(result.trades),
            above.profit,
            above.profit_costs_doubled,
            luck(above.daily),
            the_limit,
        )
        counts[got] += 1
        total += len(result.trades)
    average = (Decimal(total) / 100).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    return counts[PASS], counts[FAIL], counts[NOT_ENOUGH], average


def _test(args):
    try:
        strategy = load_strategy(args.strategy)
    except ValueError as err:
        print(err)
        return 1
    try:
        prices, closed = _closed(args.prices)
    except ValueError as err:
        print(err)
        return 1
    result = run(strategy, prices)
    if args.out is not None:
        text = json.dumps(result.to_dict(), indent=2) + "\n"
        pathlib.Path(args.out).write_bytes(text.encode("utf8"))
    print(
        f"{len(result.trades)} trades, profit {_money(result.profit)} "
        f"after costs of {_money(result.costs)}"
    )
    if closed:
        print("the newer prices stay closed: they open for a locked idea, once")
    return 0


def _future(args):
    try:
        strategy = load_strategy(args.strategy)
        prices, _ = _closed(args.prices)
    except ValueError as err:
        print(err)
        return 1
    reason = uses_the_future(strategy, prices)
    if reason is not None:
        print(reason)
        return 1
    print("no future price used")
    return 0


def _download(args):
    refused = refusal(args.out, args.key, args.end)
    if refused is not None:
        print(refused)
        return 1
    shares = TWENTY if args.shares is None else tuple(args.shares.split(","))
    source = alpaca(args.key, url=args.url, feed=args.feed)
    try:
        lines = download(args.out, args.end, source, shares, feed=args.feed)
    except SourceError as err:
        print(err)
        return 1
    print("\n".join(lines))
    return 0 if lines[-1] == "no gaps" else 1


def _serve(args):
    the_server = page.server(args.home, args.port, args.prices)
    print(
        f"the page is at http://127.0.0.1:{the_server.server_address[1]}/", flush=True
    )
    try:
        the_server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        the_server.server_close()
    return 0


def _folder_prices(folder):
    loaded = load(folder)
    shares = list(loaded)
    days = loaded[shares[0]][0]
    closes = np.column_stack([share_closes for _, share_closes in loaded.values()])
    return Prices(
        seed=None,
        kind="folder",
        days=days,
        shares=shares,
        closes=closes,
        falls={share: [] for share in shares},
    )


def _closed(folder):
    """The folder's prices, cut to the older days unless it holds invented.txt."""
    prices = _folder_prices(folder)
    if (pathlib.Path(folder) / "invented.txt").exists():
        return prices, False
    return _cut(prices, prices.shares, LAST_OLDER), True


if __name__ == "__main__":
    raise SystemExit(main())
