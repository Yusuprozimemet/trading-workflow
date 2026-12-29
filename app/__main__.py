import argparse

from app.prices import KINDS, check, invent, load, save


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
    args = parser.parse_args(argv)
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


if __name__ == "__main__":
    raise SystemExit(main())
