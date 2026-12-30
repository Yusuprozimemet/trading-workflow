import argparse
import datetime
import json
import pathlib

import numpy as np

from app.download import SourceError, alpaca, download, refusal
from app.future import uses_the_future
from app.prices import KINDS, Prices, check, invent, load, save
from app.shares import TWENTY
from app.strategy import load as load_strategy
from app.tester import _money, run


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
    args = parser.parse_args(argv)
    if args.command == "test":
        return _test(args)
    if args.command == "future":
        return _future(args)
    if args.command == "download":
        return _download(args)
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


def _test(args):
    try:
        strategy = load_strategy(args.strategy)
    except ValueError as err:
        print(err)
        return 1
    try:
        prices = _folder_prices(args.prices)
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
    return 0


def _future(args):
    try:
        strategy = load_strategy(args.strategy)
        prices = _folder_prices(args.prices)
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


if __name__ == "__main__":
    raise SystemExit(main())
