"""Does the pass mark of plan.md, decision 1, work? Invented prices only, no real ones.

Worthless idea: the gap between two shares is a random walk, so its real profit is zero before costs.
Good idea: the gap is pulled back to its average, halving every H days.
Each run is one final test: five pairs, 26 months, all judged together as one idea.
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

RUNS, WARM, DAYS, EURO = 4000, 60, 546, 2500.0
GAP_VOL = np.array([0.012, 0.011, 0.005, 0.020, 0.010])  # assumed daily movement of each pair's gap
UK_TAX = np.array([0, 0, 0, 0, 0.005])  # on buying the second share of the fifth pair (RELX)
MONTH = 21


def simulate(half_life, shared, seed):
    """Per run: daily profit before costs and daily costs of the five pairs together, trade count."""
    rng = np.random.default_rng(seed)
    n, p = WARM + DAYS, 5
    noise = np.sqrt(shared) * rng.standard_normal((RUNS, n, 1))
    noise = (noise + np.sqrt(1 - shared) * rng.standard_normal((RUNS, n, p))) * GAP_VOL
    pull = 0.0 if half_life is None else 1 - 0.5 ** (1 / half_life)
    gap = np.zeros((RUNS, n, p))
    for t in range(1, n):
        gap[:, t] = gap[:, t - 1] * (1 - pull) + noise[:, t]
    second = np.exp(np.cumsum(0.013 * rng.standard_normal((RUNS, n, p)), axis=1))
    first = second * np.exp(gap)
    side = np.zeros((RUNS, p))  # +1: own the first share, short the second
    want = np.zeros((RUNS, p))
    qa, qb = np.zeros((RUNS, p)), np.zeros((RUNS, p))
    daily, costs, trades = np.zeros((RUNS, DAYS)), np.zeros((RUNS, DAYS)), np.zeros(RUNS)
    for t in range(WARM, n):
        a, b = first[:, t], second[:, t]
        pnl = qa * (a - first[:, t - 1]) + qb * (b - second[:, t - 1])
        short = np.where(side > 0, -qb * b, -qa * a) * (side != 0)
        cost = 0.02 / 252 * short
        if t == n - 1:
            want = np.zeros((RUNS, p))  # everything is closed on the last day
        # yesterday's signal is traded at today's close
        change = want != side
        closing, opening = change & (side != 0), change & (want != 0) & (side == 0)
        for legs, tax in ((closing, side > 0), (opening, want < 0)):  # when RELX is bought
            fee = 2 * 3 + 2 * EURO * 0.0005 + EURO * UK_TAX * tax
            cost = cost + fee * legs
        trades += closing.sum(1)
        qa = np.where(opening, want * EURO / a, np.where(closing, 0, qa))
        qb = np.where(opening, -want * EURO / b, np.where(closing, 0, qb))
        side = np.where(closing, 0, np.where(opening, want, side))
        daily[:, t - WARM], costs[:, t - WARM] = pnl.sum(1), cost.sum(1)
        window = gap[:, t - WARM + 1 : t + 1]
        z = (gap[:, t] - window.mean(1)) / window.std(1, ddof=1)
        want = np.where(side != 0, np.where(side * z >= 0, 0, side), np.where(np.abs(z) > 2, -np.sign(z), 0))
    return daily, costs, trades


def t_score(x):
    return x.mean(1) / (x.std(1, ddof=1) / np.sqrt(x.shape[1]) + 1e-12)


def share(x):
    return f"{100 * x.mean():5.1f}%"


def monthly(daily):
    return daily.reshape(RUNS, -1, MONTH).sum(2)


# One-sided limits of Student's t for 5% and 2.5%: 546 days 1.648 and 1.964, 26 months 1.708 and 2.060
def luck_line(shared):
    d, _, _ = simulate(None, shared, 1)
    m = monthly(d)
    return (f"  shared movement {shared}: profit>0 {share(d.sum(1) > 0)}"
            f" | daily {share(t_score(d) > 1.648)} {share(t_score(d) > 1.964)}"
            f" | monthly {share(t_score(m) > 1.708)} {share(t_score(m) > 2.060)}")


def idea_line(idea):
    name, half_life = idea
    gross, costs, n = simulate(half_life, 0.3, 2)
    d = gross - costs
    basic = (n >= 30) & (d.sum(1) > 0) & ((gross - 2 * costs).sum(1) > 0)
    ok = basic & (t_score(d) > 1.648)
    ok_monthly = basic & (t_score(monthly(d)) > 1.708)
    fail = (n >= 30) & (d.sum(1) <= 0)
    return (f"  {name:20s} {n.mean():5.0f} {d.sum() / n.sum():10.1f}  {share(basic):>12s}"
            f"  {share(ok):>7s}  {share(fail):>7s}  {share(~ok & ~fail):>10s}  {share(ok_monthly):>12s}")


IDEAS = [("worthless", None)] + [(f"gap halves in {h} d", h) for h in (60, 40, 20, 10, 5)]

if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        luck, ideas = pool.map(luck_line, (0.0, 0.3)), pool.map(idea_line, IDEAS)
        print("A. Zero real profit, no costs: how often does luck beat the limit? (should be 5 and 2.5)")
        print(*luck, sep="\n")
        print("B. With costs, the whole pass mark (first idea, 5%, daily profits)")
        print("  idea                 trades euro/trade  no luck rule     PASS     FAIL  not enough  PASS monthly")
        print(*ideas, sep="\n")
