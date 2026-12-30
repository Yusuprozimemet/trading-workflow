"""The verdict: whether an idea's money could be luck, and what to say about it.

The chance of luck is the one-sided chance, by Student's t, of a test's daily profits averaging
this far above zero when their true average is zero. The verdict then says pass, fail or not
enough evidence, from the number of trades, the profit, the profit with costs doubled and the
chance of luck against the limit, which halves for each idea that opened the newer prices before.
A test is also counted against holding the same shares, bought on the first day and sold on the last:
a rising market, where holding makes the profit, is no profit for the idea.
"""

import math
from decimal import ROUND_HALF_UP, Decimal
from typing import NamedTuple

CENT = Decimal("0.01")

PASS = "pass"
FAIL = "fail"
NOT_ENOUGH = "not enough evidence"

MIN_TRADES = 30
FIRST_LIMIT = 0.05


def _t_above(t, nu):
    """The one-sided chance of a Student's t with nu degrees of freedom being at least t.

    The exact finite series for integer nu, from Abramowitz and Stegun, Handbook of
    Mathematical Functions, formulas 26.7.3 and 26.7.4. The angle keeps t's sign, so a
    negative t gives a figure over 0.5.
    """
    theta = math.atan(t / math.sqrt(nu))
    cos = math.cos(theta)
    cos2 = cos * cos
    if nu % 2 == 1:
        s = 0.0
        if nu > 1:
            term = cos
            s = term
            for k in range(3, nu - 1, 2):
                term *= cos2 * (k - 1) / k
                s += term
        a = (2 / math.pi) * (theta + math.sin(theta) * s)
    else:
        term = 1.0
        s = 1.0
        for k in range(2, nu - 1, 2):
            term *= cos2 * (k - 1) / k
            s += term
        a = math.sin(theta) * s
    return (1 - a) / 2


def luck(daily):
    """The one-sided chance that the average of these daily amounts is this far above zero by luck."""
    n = len(daily)
    # no day, one day, or a deviation of zero: compared before any conversion, since 0.1 three
    # times has a float deviation of 1.7e-17
    if all(x == daily[0] for x in daily):
        return 1.0
    xs = [float(x) for x in daily]
    m = sum(xs) / n
    s = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    if s == 0.0:
        return 1.0
    t = m / (s / math.sqrt(n))
    return _t_above(t, n - 1)


def limit(opened):
    """The highest chance of luck that passes: 0.05, halved once for each idea that opened the newer prices before."""
    return FIRST_LIMIT / 2**opened


def verdict(trades, profit, profit_costs_doubled, luck, limit):
    """Pass, fail or not enough evidence, in the order of the rules: the first row that holds decides."""
    if trades < MIN_TRADES:
        return NOT_ENOUGH
    if profit < 0:
        return FAIL
    if profit == 0:
        return NOT_ENOUGH
    if profit_costs_doubled <= 0:
        return NOT_ENOUGH
    if luck >= limit:
        return NOT_ENOUGH
    return PASS


class Holding(NamedTuple):
    each: Decimal  # money per share, to the cent
    proceeds: list  # of Decimal, in the order of prices.shares
    cost_bought: list  # of Decimal, same order
    cost_sold: list  # of Decimal, same order
    daily: list  # of Decimal, one profit a day
    costs: Decimal  # sum of cost_bought and cost_sold
    profit: Decimal  # sum of daily


class AboveHolding(NamedTuple):
    money: Decimal
    holding: Holding
    daily: list  # of Decimal
    profit: Decimal
    profit_costs_doubled: Decimal


def _to_cent(number):
    return number.quantize(CENT, rounding=ROUND_HALF_UP)


def _total(numbers):
    return sum(numbers, Decimal(0))


def _close(prices, row, j):
    # read as the tester reads it, to the cent
    return Decimal(f"{prices.closes[row, j]:.2f}")


def _value(prices, row, shares):
    """The value of the shares at one row's closes, each share to the cent."""
    return _total(_to_cent(s * _close(prices, row, j)) for j, s in enumerate(shares))


def _changes(values, opening):
    """The change from each value to the next; the first change starts from opening."""
    before = [opening] + values[:-1]
    return [value - was for value, was in zip(values, before)]


def _money_in_market(days):
    """The average of the money in the market over every day but the last, to the cent."""
    if len(days) < 2:
        return Decimal(0)
    return _to_cent(_total(d.in_market for d in days[:-1]) / (len(days) - 1))


def holding(prices, days, money, cost_rate):
    """What holding the same shares would have made: an equal part of money in each share at the
    first day's close, sold at the last day's close, with the tester's costs."""
    if not days:
        return Holding(Decimal(0), [], [], [], [], Decimal(0), Decimal(0))
    n = len(prices.shares)
    each = _to_cent(money / n)
    start = prices.days.index(days[0])
    last = start + len(days) - 1
    # the shares are never rounded, as the tester's are not
    shares = [each / _close(prices, start, j) for j in range(n)]
    proceeds = [_to_cent(s * _close(prices, last, j)) for j, s in enumerate(shares)]
    cost_bought = [_to_cent(cost_rate * each) for _ in range(n)]
    cost_sold = [_to_cent(cost_rate * p) for p in proceeds]
    values = [_value(prices, row, shares) for row in range(start, last + 1)]
    daily = _changes(values, each * n)
    # the money put in and the buying costs come off the first day, the selling costs the last
    daily[0] -= _total(cost_bought)
    daily[-1] -= _total(cost_sold)
    costs = _total(cost_bought) + _total(cost_sold)
    return Holding(each, proceeds, cost_bought, cost_sold, daily, costs, _total(daily))


def above_holding(result, prices):
    """The idea's profit and chance of luck counted against holding the same shares, on the money
    the idea had in the market on average."""
    # a test of no days needs no case of its own: holding of no days is all zeros and empty
    # lists, so profit is the sum of no days, which result.profit then is too
    money = _money_in_market(result.days)
    h = holding(prices, [d.day for d in result.days], money, result.cost_rate)
    values = [d.value for d in result.days]
    idea = _changes(values, result.amount * len(prices.shares))
    daily = [mine - held for mine, held in zip(idea, h.daily)]
    profit_costs_doubled = result.profit_costs_doubled - (h.profit - h.costs)
    return AboveHolding(money, h, daily, _total(daily), profit_costs_doubled)
