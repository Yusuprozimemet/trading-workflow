"""The verdict: whether an idea's money could be luck, and what to say about it.

The chance of luck is the one-sided chance, by Student's t, of a test's daily profits averaging
this far above zero when their true average is zero. The verdict then says pass, fail or not
enough evidence, from the number of trades, the profit, the profit with costs doubled and the
chance of luck against the limit, which halves for each idea that opened the newer prices before.
"""

import math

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
