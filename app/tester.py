"""The tester: trade a strategy's decisions on the prices and count what the money did.

A decision made on one day is traded at the close of the next day, for a fixed amount of one
share, and each buy and each sell pays a cost. A share the strategy does not own may be sold
short and bought back later, and the borrowing of it is charged each day it is held. Money is
kept to the cent; a share held is not.
"""

import dataclasses
import datetime
import json
from decimal import ROUND_HALF_UP, Decimal
from typing import NamedTuple

import numpy as np

CENT = Decimal("0.01")


class Trade(NamedTuple):
    share: str  # e.g. "AAA"
    decided: datetime.date  # the day of the decision that opened the trade
    bought: datetime.date  # a long: the day bought; a short: the day bought back
    bought_at: Decimal  # that day's close, two decimals
    shares: Decimal  # amount / the price it was opened at, never rounded
    amount: Decimal  # a long: the amount bought; a short: what the buy-back cost, to the cent
    sold: datetime.date  # a long: the day sold; a short: the day sold short
    sold_at: Decimal  # that day's close, two decimals
    proceeds: Decimal  # a long: shares * sold_at, to the cent; a short: the amount
    cost_bought: Decimal  # cost_rate * amount, to the cent
    cost_sold: Decimal  # cost_rate * proceeds, to the cent
    profit: Decimal  # proceeds - amount - cost_bought - cost_sold - borrow
    at_end: bool  # True when "closed at the end"
    side: str  # "long", or "short" for a share sold that was not owned
    borrow: Decimal  # the borrowing paid, to the cent; 0 for a long


class Day(NamedTuple):
    day: datetime.date
    # cash, plus each long's shares * close, minus each short's, each rounded to the cent
    value: Decimal
    in_market: Decimal  # amount * open trades after that day's trades


class Result(NamedTuple):
    name: str  # strategy.name
    settings: dict  # the settings used
    amount: Decimal
    cost_rate: Decimal
    trades: list  # of Trade, in the order they were closed (closed-at-end ones last, by share order)
    days: list  # of Day, one per day of the test (from `first` on)
    profit: Decimal  # last value - first cash
    costs: Decimal  # sum of all cost_bought, cost_sold and borrow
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
        "side": trade.side,
        "borrow": _money(trade.borrow),
    }


def _decisions(name, label, decided, days):
    """The decisions as an array of one row per day, or the ValueError a bad answer earns."""
    decided = np.asarray(decided)
    if len(decided) != days:
        raise ValueError(f"{name}: {label} gave {len(decided)} days for {days}")
    if decided.dtype != bool:
        raise ValueError(f"{name}: {label} gave numbers, not yes or no")
    return decided


def _asked(strategy, label, closes, ind, settings):
    """The answer for a short sale or a cover, or no day at all when the strategy has none."""
    ask = getattr(strategy, label)
    if ask is None:
        return np.zeros(closes.shape, dtype=bool)
    return _decisions(strategy.name, label, ask(closes, ind, settings), len(closes))


def _start(days, first):
    """The index of the first day on or after `first`, or 0 when there is no `first`."""
    if first is None:
        return 0
    return next((number for number, day in enumerate(days) if day >= first), len(days))


@dataclasses.dataclass
class _Open:
    """A trade still open: a long holds shares, a short owes them."""

    side: str  # "long", or "short"
    decided: datetime.date  # the day of the decision that opened it
    opened: datetime.date  # the day of the first order
    opened_at: Decimal  # that day's close
    shares: Decimal  # amount / opened_at, never rounded
    cost: Decimal  # the cost of the first order, to the cent
    borrow: Decimal = Decimal(0)  # the borrowing so far, never rounded


class _Book:
    """The cash, the open trades and the closed trades of one run, day by day."""

    def __init__(self, prices, amount, cost_rate, borrow_rate):
        self.dates = prices.days
        self.shares = prices.shares
        self.closes = prices.closes
        self.count = len(prices.days)
        self.amount = _cent(amount)
        self.cost_rate = cost_rate
        self.daily = borrow_rate / 252
        self.cash = self.amount * len(prices.shares)
        self.first_cash = self.cash
        self.open = {}  # share index -> _Open
        self.trades = []

    def close(self, share, day):
        return Decimal(f"{self.closes[day, share]:.2f}")

    def open_trade(self, share, day, side):
        """Open a trade for the amount at the close of `day`, on the decision of the day before."""
        price = self.close(share, day)
        cost = _cent(self.cost_rate * self.amount)
        self.open[share] = _Open(
            side=side,
            decided=self.dates[day - 1],
            opened=self.dates[day],
            opened_at=price,
            shares=self.amount / price,
            cost=cost,
        )
        if side == "long":
            self.cash -= self.amount + cost
        else:
            self.cash += self.amount - cost

    def charge(self, day):
        """Add the day's borrowing of each open short to what it owes, unrounded."""
        for share, held in self.open.items():
            if held.side == "short":
                held.borrow += self.daily * held.shares * self.close(share, day)

    def close_trade(self, share, day, at_end=False):
        """Close the whole holding at the close of `day`: sell a long, buy back a short."""
        held = self.open.pop(share)
        price = self.close(share, day)
        worth = _cent(held.shares * price)
        cost = _cent(self.cost_rate * worth)
        borrow = _cent(held.borrow)
        if held.side == "long":
            bought, bought_at = held.opened, held.opened_at
            amount, cost_bought = self.amount, held.cost
            sold, sold_at = self.dates[day], price
            proceeds, cost_sold = worth, cost
            self.cash += worth - cost - borrow
        else:
            sold, sold_at = held.opened, held.opened_at
            proceeds, cost_sold = self.amount, held.cost
            bought, bought_at = self.dates[day], price
            amount, cost_bought = worth, cost
            self.cash -= worth + cost + borrow
        profit = proceeds - amount - cost_bought - cost_sold - borrow
        self.trades.append(
            Trade(
                share=self.shares[share],
                decided=held.decided,
                bought=bought,
                bought_at=bought_at,
                shares=held.shares,
                amount=amount,
                sold=sold,
                sold_at=sold_at,
                proceeds=proceeds,
                cost_bought=cost_bought,
                cost_sold=cost_sold,
                profit=profit,
                at_end=at_end,
                side=held.side,
                borrow=borrow,
            )
        )

    def trade(self, day, buy, sell, short, cover):
        """Trade the decisions of the day before at the close of `day`, share by share."""
        # a trade opened on the last day but one, or later, has no day left to be held in
        opening = day <= self.count - 2
        for share in np.nonzero(buy | sell | short | cover)[0]:
            share = int(share)
            if share in self.open:
                # a long is closed by a sell, a short by a cover; the other decision does nothing
                closing = sell if self.open[share].side == "long" else cover
                if closing[share]:
                    self.close_trade(share, day)
            elif opening and buy[share]:
                self.open_trade(share, day, "long")
            elif opening and short[share]:
                self.open_trade(share, day, "short")

    def close_all(self, day):
        for share in sorted(self.open):
            self.close_trade(share, day, at_end=True)

    def value(self, day):
        total = self.cash
        for share, held in self.open.items():
            worth = _cent(held.shares * self.close(share, day))
            if held.side == "long":
                total += worth
            else:
                total -= worth
            total -= _cent(held.borrow)
        return total

    def in_market(self):
        return self.amount * len(self.open)


def run(
    strategy,
    prices,
    settings=None,
    first=None,
    amount=1000,
    cost_rate="0.001",
    borrow_rate="0.02",
):
    """Trade the strategy's decisions on the prices, and return the trades and the days."""
    if settings is None:
        settings = strategy.settings
    amount = Decimal(str(amount))
    cost_rate = Decimal(str(cost_rate))
    borrow_rate = Decimal(str(borrow_rate))
    closes = prices.closes
    n = len(prices.days)
    ind = strategy.indicators(closes, settings)
    buy = _decisions(strategy.name, "buy", strategy.buy(closes, ind, settings), n)
    sell = _decisions(strategy.name, "sell", strategy.sell(closes, ind, settings), n)
    short = _asked(strategy, "short", closes, ind, settings)
    cover = _asked(strategy, "cover", closes, ind, settings)
    book = _Book(prices, amount, cost_rate, borrow_rate)
    start = _start(prices.days, first)
    days = []
    for day in range(start, n):
        # the decisions of day - 1 are traded at this day's close, so day `start` trades none
        if day > start:
            book.charge(day)
            book.trade(day, buy[day - 1], sell[day - 1], short[day - 1], cover[day - 1])
        if day == n - 1:
            book.close_all(day)
        days.append(Day(prices.days[day], book.value(day), book.in_market()))
    profit = (days[-1].value if days else book.first_cash) - book.first_cash
    costs = sum(
        (t.cost_bought + t.cost_sold + t.borrow for t in book.trades), Decimal(0)
    )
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
