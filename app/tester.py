"""The tester: trade a strategy's decisions on the prices and count what the money did.

A decision made on one day is traded at the close of the next day, for a fixed amount of one
share, and each buy and each sell pays a cost. Money is kept to the cent; a share held is not.
"""

import datetime
import json
from decimal import ROUND_HALF_UP, Decimal
from typing import NamedTuple

import numpy as np

CENT = Decimal("0.01")


class Trade(NamedTuple):
    share: str  # e.g. "AAA"
    decided: datetime.date  # the day of the decision
    bought: datetime.date  # the next day of the prices
    bought_at: Decimal  # that day's close, two decimals
    shares: Decimal  # amount / bought_at, never rounded
    amount: Decimal  # the amount bought (the `amount` argument), two decimals
    sold: datetime.date
    sold_at: Decimal
    proceeds: Decimal  # shares * sold_at, rounded half up to the cent
    cost_bought: Decimal  # cost_rate * amount, to the cent
    cost_sold: Decimal  # cost_rate * proceeds, to the cent
    profit: Decimal  # proceeds - amount - cost_bought - cost_sold
    at_end: bool  # True when "closed at the end"


class Day(NamedTuple):
    day: datetime.date
    # cash, plus each open trade's shares * close rounded to the cent
    value: Decimal
    in_market: Decimal  # amount * open trades after that day's trades


class Result(NamedTuple):
    name: str  # strategy.name
    settings: dict  # the settings used
    amount: Decimal
    cost_rate: Decimal
    trades: list  # of Trade, in the order they were sold (closed-at-end ones last, by share order)
    days: list  # of Day, one per day of the test (from `first` on)
    profit: Decimal  # last value - first cash
    costs: Decimal  # sum of all cost_bought and cost_sold
    profit_costs_doubled: Decimal  # profit - costs

    def to_dict(self):
        """The record of the test as plain values, which json writes as they are."""
        return {
            "name": self.name,
            "settings": json.loads(json.dumps(self.settings)),
            "amount": _money(self.amount),
            "cost_rate": str(self.cost_rate),
            "trades": [_trade_record(trade) for trade in self.trades],
            "days": [
                {
                    "day": day.day.isoformat(),
                    "value": _money(day.value),
                    "in_market": _money(day.in_market),
                }
                for day in self.days
            ],
            "profit": _money(self.profit),
            "costs": _money(self.costs),
            "profit_costs_doubled": _money(self.profit_costs_doubled),
        }


def _cent(number):
    return Decimal(number).quantize(CENT, rounding=ROUND_HALF_UP)


def _money(number):
    return str(_cent(number))


def _trade_record(trade):
    """One trade as plain values: dates as text, money to the cent, shares as they are."""
    return {
        "share": trade.share,
        "decided": trade.decided.isoformat(),
        "bought": trade.bought.isoformat(),
        "bought_at": _money(trade.bought_at),
        "shares": str(trade.shares),
        "amount": _money(trade.amount),
        "sold": trade.sold.isoformat(),
        "sold_at": _money(trade.sold_at),
        "proceeds": _money(trade.proceeds),
        "cost_bought": _money(trade.cost_bought),
        "cost_sold": _money(trade.cost_sold),
        "profit": _money(trade.profit),
        "at_end": bool(trade.at_end),
    }


def _decisions(name, label, decided, days):
    """The decisions as an array of one row per day, or the ValueError a bad answer earns."""
    decided = np.asarray(decided)
    if len(decided) != days:
        raise ValueError(f"{name}: {label} gave {len(decided)} days for {days}")
    if decided.dtype != bool:
        raise ValueError(f"{name}: {label} gave numbers, not yes or no")
    return decided


def _start(days, first):
    """The index of the first day on or after `first`, or 0 when there is no `first`."""
    if first is None:
        return 0
    return next((number for number, day in enumerate(days) if day >= first), len(days))


class _Book:
    """The cash, the open trades and the closed trades of one run, day by day."""

    def __init__(self, prices, amount, cost_rate):
        self.dates = prices.days
        self.shares = prices.shares
        self.closes = prices.closes
        self.count = len(prices.days)
        self.amount = _cent(amount)
        self.cost_rate = cost_rate
        self.cash = self.amount * len(prices.shares)
        self.first_cash = self.cash
        self.open = {}  # share index -> (decided, bought, bought_at, shares, cost_bought)
        self.trades = []

    def close(self, share, day):
        return Decimal(f"{self.closes[day, share]:.2f}")

    def buy(self, share, day):
        """Buy for the amount at the close of `day`, on the decision of the day before."""
        bought_at = self.close(share, day)
        cost = _cent(self.cost_rate * self.amount)
        shares = self.amount / bought_at
        self.open[share] = (
            self.dates[day - 1],
            self.dates[day],
            bought_at,
            shares,
            cost,
        )
        self.cash -= self.amount + cost

    def sell(self, share, day, at_end=False):
        """Sell the whole holding at the close of `day`."""
        decided, bought, bought_at, shares, cost_bought = self.open.pop(share)
        sold_at = self.close(share, day)
        proceeds = _cent(shares * sold_at)
        cost_sold = _cent(self.cost_rate * proceeds)
        profit = proceeds - self.amount - cost_bought - cost_sold
        self.cash += proceeds - cost_sold
        self.trades.append(
            Trade(
                share=self.shares[share],
                decided=decided,
                bought=bought,
                bought_at=bought_at,
                shares=shares,
                amount=self.amount,
                sold=self.dates[day],
                sold_at=sold_at,
                proceeds=proceeds,
                cost_bought=cost_bought,
                cost_sold=cost_sold,
                profit=profit,
                at_end=at_end,
            )
        )

    def trade(self, day, buy, sell):
        """Trade the decisions of the day before at the close of `day`, share by share."""
        # a buy on the last day but one, or later, has no day left to be held in
        buying = day <= self.count - 2
        for share in np.nonzero(buy | sell)[0]:
            share = int(share)
            if share in self.open:
                if sell[share]:
                    self.sell(share, day)
            elif buy[share] and buying:
                self.buy(share, day)

    def close_all(self, day):
        for share in sorted(self.open):
            self.sell(share, day, at_end=True)

    def value(self, day):
        total = self.cash
        for share, (_, _, _, shares, _) in self.open.items():
            total += _cent(shares * self.close(share, day))
        return total

    def in_market(self):
        return self.amount * len(self.open)


def run(strategy, prices, settings=None, first=None, amount=1000, cost_rate="0.001"):
    """Trade the strategy's decisions on the prices, and return the trades and the days."""
    if settings is None:
        settings = strategy.settings
    amount = Decimal(str(amount))
    cost_rate = Decimal(str(cost_rate))
    closes = prices.closes
    n = len(prices.days)
    ind = strategy.indicators(closes, settings)
    buy = _decisions(strategy.name, "buy", strategy.buy(closes, ind, settings), n)
    sell = _decisions(strategy.name, "sell", strategy.sell(closes, ind, settings), n)
    # asked now so that a bad answer is refused; Day 10's Track B trades them
    if strategy.short is not None:
        _decisions(strategy.name, "short", strategy.short(closes, ind, settings), n)
    if strategy.cover is not None:
        _decisions(strategy.name, "cover", strategy.cover(closes, ind, settings), n)
    book = _Book(prices, amount, cost_rate)
    start = _start(prices.days, first)
    days = []
    for day in range(start, n):
        # the decisions of day - 1 are traded at this day's close, so day `start` trades none
        if day > start:
            book.trade(day, buy[day - 1], sell[day - 1])
        if day == n - 1:
            book.close_all(day)
        days.append(Day(prices.days[day], book.value(day), book.in_market()))
    profit = (days[-1].value if days else book.first_cash) - book.first_cash
    costs = sum((t.cost_bought + t.cost_sold for t in book.trades), Decimal(0))
    return Result(
        name=strategy.name,
        settings=settings,
        amount=amount,
        cost_rate=cost_rate,
        trades=book.trades,
        days=days,
        profit=profit,
        costs=costs,
        profit_costs_doubled=profit - costs,
    )
