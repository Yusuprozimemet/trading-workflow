# Papertrail plan

<!-- The five decisions were agreed on 2026-12-29; the rest is a draft. plan.md says what and why; day specs will say how. -->

A program that tests trading ideas on Dutch shares honestly, records every idea it tried, and
follows the ones that pass with fake money. It works the way agentic-workflow-driver works: the
rules are written first, a check is trusted only after it has been seen to fail, everything is
recorded, and a person decides. The driver builds this app; the trading workflow runs inside it.

**A good result is an honest answer.** "This idea does not make money" is a likely answer, and the
app has done its job when it says so.

## Verdict: the sums are easy, not fooling ourselves is hard

| Hard part | Why | Fix |
|---|---|---|
| **Tuning and scoring on the same prices** | The old notebooks did this; almost any rule looks good on the prices it was chosen on | Phase 0: prices are split by date; the newer part opens only for a locked idea, once, and each opening is recorded |
| **Many tries** | Of enough ideas, one passes by luck | Phase 1: every try is counted, and each final test must clear a harder mark than the one before |
| **Costs** | Broker fees, the buy/sell price gap and borrowing for a short can remove a small profit | Phase 0: no result is ever shown without costs |
| **Using tomorrow's price today** | One wrong row makes a rule look brilliant | Phase 0: a signal on one day is traded on the next; a test plants a future price and must see it refused |
| **Accounting for shorts** | An old notebook turned 1,000 euros into 1,775 by counting the sale money of a short as profit | Phase 0: both shares are booked, and tests use small trades worked out by hand |
| **Few trades** | Five pairs gave 156 trades in 7.5 years, about 45 expected in the final test | Fewer than 30 trades is "not enough evidence", never a pass; pairs are judged together |
| **Price data** | Yahoo's terms forbid automatic collection without its permission, private use included | Phase 0: a paid source (decision 5); prices are saved once, tested from the saved copy, and recent ones are compared with Euronext |
| **Private data on a public page** | One careless export publishes a portfolio | Phase 2: two dashboards, and the public one is built only from a short list of allowed fields |

## Four rules that do not change

1. **Programs calculate, agents do not.** An agent may propose, check and explain. Every number
   comes from tested code.
2. **No real orders.** The app holds no broker key and cannot place an order.
3. **Every idea is counted,** failures included. Nothing is deleted from the record.
4. **Private stays on this computer.** See "Two dashboards".

## Two dashboards

| | Local dashboard | Public dashboard (GitHub Pages) |
|---|---|---|
| Shows | Everything: prices, charts, trades, fake-money account, later the portfolio and news | The ideas, their rules and pass marks, how many were tried, and the verdicts |
| Never shows | | Portfolio, amounts owned, price data or price charts, keys, chat ids |
| Lives | On this computer only, opened in the browser | Published from the repository |

- **Information goes one way.** The local side writes one small file of allowed fields, and the
  public page is built from that file alone. A field that is not on the list is refused, and a
  test plants a private field to see it refused.
- **Private data is kept in a folder outside the repository,** so a wrong commit cannot include it.
- **GitHub never needs the private data.** Its checks run on small invented prices. The daily run
  happens on this computer.
- **Telegram messages leave this computer too.** They carry idea names, verdicts and questions,
  not the portfolio or its amounts.

## How an idea moves

```mermaid
flowchart TD
    A["Idea card: rule, reason, pass mark"] --> B{"Maintainer approves?"}
    B -->|no| A
    B -->|yes| C["Test on older prices"]
    C --> D["Check for mistakes"]
    D --> E{"Good enough?"}
    E -->|no| X["Recorded as failed"]
    E -->|yes| F["Lock it, then one test on newer prices"]
    F --> G{"Pass mark met?"}
    G -->|no| X
    G -->|yes| H["Fake money, day by day"]
    X --> L["Local dashboard"]
    H --> L
    L -->|allowed fields only| P["Public dashboard"]
```

## Phases

Each phase is useful alone, and the work can stop after any of them.

### Phase 0 - Prices and the honest tester
Download, save and check daily prices; the split by date; the tester with next-day trades, both
shares and costs. **Done when** hand-worked examples give the exact expected cents, and planted
faults (a missing day, a split, a future price) are each caught.

### Phase 1 - The first idea: Dutch pairs
Candidates, chosen by business and not by profit: ASR/NN, ING/ABN AMRO, Heineken/Heineken Holding,
ASM International/BESI, Wolters Kluwer/RELX. The idea card, the lock, the count of tries and the
one final test. **Done when** the pairs have a verdict: pass, fail or not enough evidence.

### Phase 2 - Two dashboards
The local page first, then the public page from the allowed fields. **Done when** the planted
private field is refused, and the public page shows the Phase 1 verdict even if it is a failure.

### Phase 3 - The daily run and Telegram
After the market closes: new prices, checks, the fake-money account, a short message. Approvals
and stop from the phone. **Done when** it has run for ten market days, and a missed day is
reported and caught up without a double trade.

### Phase 4 - Agents
One agent proposes idea cards, another looks for mistakes in a test. Neither changes a number,
approves an idea or opens the newer prices. **Done when** the checking agent has been counted on
tests with known, planted mistakes.

### Phase 5 - The loop
Proposes, tests and records ideas without a person, within a fixed limit of ideas a week. The
final test still waits for the maintainer.

### Later, not planned in detail
Buying after a sharp fall, following a trend, the portfolio page and the daily news report. The
last two are private and belong on the local dashboard only.

## Stopping points

- **After Phase 1.** If the pairs fail, decide: another idea, or stop here.
- **After Phase 3.** Has the daily run been worth reading? If not, agents and a loop add nothing.
- **Real money** is outside this plan. It would be the maintainer's own decision.

## Decisions, agreed by the maintainer on 2026-12-29

The work is about testing ideas on saved prices and, later, fake money. Real trading is not a goal.

### 1. The pass mark

The final test gives one of three verdicts. The five pairs are one idea and get one verdict.

| Verdict | When |
|---|---|
| **Pass** | At least 30 trades, a profit after costs, still a profit with every cost doubled, and luck is an unlikely explanation (below) |
| **Fail** | At least 30 trades, and no profit after costs |
| **Not enough evidence** | Everything else |

**Luck:** the chance that an idea with no real profit would score this well must be under 5% for the
first idea that opens the newer prices, 2.5% for the second, and half again for each one after.
However many ideas are tried, the chance of ever passing a worthless one then stays under about
10%. A profit alone is too weak a mark: a worthless idea shows one almost half the time before
costs. The chance is calculated from the daily profits of all five pairs added together, not from
single trades, because trades overlap in time (a one-sided Student's t test).

**Tried on invented prices** (`python checks/pass_mark.py`, 4,000 made-up final tests for each idea):

| Invented idea | Pass | Fail | Not enough evidence |
|---|---|---|---|
| Worthless | 0.5% | 80% | 19% |
| Weak: a gap halves in 40 days | 23% | 10% | 68% |
| Good: a gap halves in 20 days | 76% | 0% | 24% |
| Strong: a gap halves in 10 days | 99.8% | 0% | 0.2% |

So the mark stops worthless ideas and lets strong ones through, but misses most weak ones. Costs do
most of the stopping: without them, luck beat the 5% limit in 5.3% to 6.0% of worthless tests,
slightly more than intended. Real prices jump and change their behaviour more than invented ones,
so real results will be less clear. The trial assumed a trade closes when the gap is back at its
average; Phase 1's idea card must state the closing rule.

### 2. The costs

Based on DEGIRO's fee list of 29 October 2026, for 2,500 euros in each share of a pair:

| Cost | Used in the tester | Source |
|---|---|---|
| Each order | 3 euros (2 commission, 1 handling); a pair trade has four orders | DEGIRO |
| Borrowing the short share | 2% a year of its daily value | DEGIRO asks 1%, 1.5% or 2% by risk category; the highest, until each share's category is known |
| Dividend on the short share | Paid in full by us | DEGIRO |
| Buy/sell price gap | 0.05% of each order | **An assumption, not looked up.** Measure it per share in Phase 0 |
| UK tax on buying RELX | 0.5% of each purchase | **Unsettled** whether it applies in Amsterdam; charged until a broker or RELX says no |

A 30-day pair trade then costs about 21 euros, or 0.4% of the 5,000 euros traded: 12 in fees, 5 in
price gap and 4 in borrowing. RELX adds about 12.50. The fee per order is fixed, so smaller trades
cost more in proportion: with 1,000 euros a share the fees alone are 0.6%.

Shorting at DEGIRO needs an Active or Trader account, category D shares cannot be shorted, and a
short can be called back at any moment. The tester cannot model a call-back; the verdict says so.
Today's fees are used for every year, so old results show what the idea would cost now.

### 3. Which prices are "newer"

**1 November 2024 to 31 December 2026.** The old notebooks stopped in October 2024, so no search of
ours has touched these prices. That is cleaner than starting in 2024, and gives more trades than
starting in 2025: about 45 expected against 41. Everything before is for building and tuning. The
fake-money account, on prices that do not exist yet, stays the only fully unseen test.

### 4. The name, and public or private

**`papertrail`, public from the first commit, with no licence for now.** Paper money, and a trail of
every idea tried. A public repository gets GitHub Pages and its checks free. It holds code, rules and
verdicts, never prices or private data, not even in old commits. The folder is still called
`trading-workflow` until it can be renamed, and nothing is on GitHub yet.

### 5. Where prices come from (new)

**EODHD, 19.99 euros a month, cancellable monthly, instead of Yahoo.** Yahoo's terms forbid collecting
data "using any automated means" without permission, so a daily run should not be built on it. EODHD
lists Euronext Amsterdam and lets a private person store and analyse the data. It forbids
redistributing or displaying it. Before paying, ask EODHD three things: whether its history covers all
ten shares from 2016, whether saved prices may be kept after cancelling, and whether verdicts and
trade counts may be published.

## Checked and not checked

Checked on 2026-12-29:
- Yahoo has daily prices for all ten shares; the pairs share a history from 10 June 2016.
- For ASR, Wolters Kluwer and RELX, 510 days of closing prices matched Euronext within 0.2%.
- Trades were counted on prices up to the end of 2023, with no profit calculated. The rule was a
  gap of 2 standard deviations from its 60-day average. Other settings gave 21 to 206 trades in
  three years.
- DEGIRO's fees and shorting rules, from its [fee list](https://www.degiro.nl/data/pdf/Tarievenoverzicht.pdf)
  and [help page](https://www.degiro.nl/helpdesk/handelsmogelijkheden/kan-ik-short-gaan-bij-degiro).
- [Yahoo's terms](https://legal.yahoo.com/ie/en/yahoo/terms/otos/index.html), and EODHD's
  [prices](https://eodhd.com/pricing) and [terms](https://eodhd.com/financial-apis/terms-conditions).

Not checked:
- Each share's DEGIRO risk category, and whether it can be shorted there now.
- The real buy/sell price gap of each share.
- Whether UK tax applies to RELX bought in Amsterdam.
- EODHD's prices themselves, and its answers to the three questions in decision 5.
- Interactive Brokers' fees, as a comparison: its pages refused to open.
- Euronext prices for the other seven shares.
