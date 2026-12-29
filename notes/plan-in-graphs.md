# The plan in graphs

Graphs of [plan.md](../plan.md). If they disagree, plan.md is right.

## 1. The goal: a verdict you can trust, not profit

```mermaid
flowchart LR
    A["Idea"] --> B["Honest test"] --> C["Verdict"] --> D["Record"]
```

## 2. The proof: five planted ideas, and what the workflow must say

```mermaid
flowchart LR
    A["Worthless idea"] --> A2["Not a pass, in at least 95 of 100 invented price sets"]
    T["Worthless idea, tuned to look good"] --> T2["Not a pass on newer prices, in at least 95 of 100"]
    B["Good idea"] --> B2["Pass, in at least 95 of 100"]
    C["Cheating idea: uses tomorrow's price"] --> C2["Refused, with the reason"]
    D["Idea changed after it was locked"] --> D2["Refused, with the reason"]
    A2 --> R["All five right, for each kind of idea: a real idea may go in"]
    T2 --> R
    B2 --> R
    C2 --> R
    D2 --> R
```

## 3. The life of one idea: every end is recorded

```mermaid
stateDiagram-v2
    state "Idea card" as Card
    state "Test on older prices" as Old
    state "One test on newer prices" as New
    state "Not enough evidence" as Unsure
    state "Fake money, day by day" as Fake
    [*] --> Card
    Card --> Old: you approve
    Old --> Refused: mistake or cheat
    Old --> Failed: fewer than 30 trades, or no profit
    Old --> Locked: good enough
    Locked --> New: one try only
    New --> Pass
    New --> Fail
    New --> Unsure
    Pass --> Fake
```

## 4. The final verdict

```mermaid
flowchart TD
    A{"At least 30 trades?"} -->|no| N["Not enough evidence"]
    A -->|yes| B{"Profit after costs? For dip and trend ideas: more than holding"}
    B -->|no| F["Fail"]
    B -->|yes| C{"Still a profit with double costs?"}
    C -->|no| N
    C -->|yes| D{"Chance of luck under the limit?"}
    D -->|no| N
    D -->|yes| P["Pass"]
```

```mermaid
xychart-beta
    title "The limit for luck: halved for each idea that opens the newer prices"
    x-axis ["1st idea", "2nd idea", "3rd idea", "4th idea"]
    y-axis "Limit in %" 0 --> 5
    bar [5, 2.5, 1.25, 0.625]
```

## 5. The pass mark, tried on invented prices: pairs only so far

```mermaid
xychart-beta
    title "How often an invented pairs idea passes, in 4,000 price sets each"
    x-axis ["Worthless", "Weak", "Good", "Strong"]
    y-axis "Pass in %" 0 --> 100
    bar [0.9, 57.5, 98, 100]
```

## 6. The first real idea: BBRSI, buy the dip

```mermaid
flowchart TD
    A["Each day, for each of twenty US shares"] --> B{"Price below the lower band, and RSI under 30?"}
    B -->|no| A
    B -->|yes| C["Next day: buy"]
    C --> D{"RSI over 70, or price above the upper band?"}
    D -->|no| D2["Keep holding"] --> D
    D -->|yes| E["Next day: sell"]
    E --> F["Count: did it make more than holding the share?"]
```

## 7. Later ideas, in Phase 5: pairs and trend

```mermaid
flowchart TD
    A["Watch the gap between two similar shares, such as Coca-Cola and Pepsi"] --> B{"Gap unusually wide?"}
    B -->|no| A
    B -->|yes| C["Next day: buy the cheap one, sell the dear one"]
    C --> D{"Gap back at its average?"}
    D -->|no| D2["Keep waiting"] --> D
    D -->|yes| E["Next day: close the trade"]
```

```mermaid
flowchart LR
    A{"MACD line crosses above its signal line?"} -->|yes| B["Next day: buy"]
    B --> C{"MACD line crosses below?"}
    C -->|yes| D["Next day: sell"]
    D --> A
```

## 8. One set of shares, used twice

```mermaid
flowchart LR
    S["Twenty US shares: two from each of ten lines of business"] --> D["Dip idea: twenty single shares"]
    S --> P["Pairs idea: ten pairs"]
```

## 9. Two boxes of prices

```mermaid
flowchart LR
    A["Older prices, 2016 to Oct 2024: develop the idea"] --> L["Lock the idea"] --> B["Newer prices, Nov 2024 to Dec 2026: opened once"] --> V["Verdict"]
```

## 10. Who may see what

```mermaid
flowchart LR
    subgraph PC["Only on your computer"]
        P["Real prices, key, portfolio"]
        R["Results of real ideas"]
    end
    subgraph GH["Public on GitHub"]
        C["Code, plan, invented prices"]
    end
    You["You"] -->|"start every real run"| P
    P --> R
    Agents["Agents"] -->|"build and test"| C
    Agents -.-x|"never see"| P
```

## 11. One app, five parts

```mermaid
flowchart TD
    P["Shared: saved prices"] --> T["Shared: tester and idea workflow"]
    T --> A["1. Dip checker"]
    T --> B["2. Pairs checker"]
    T --> C["3. Trend checker"]
    P --> D["4. My portfolio"]
    P --> E["5. Daily report"]
    A --> L["Shared: local dashboard"]
    B --> L
    C --> L
    D --> L
    E --> L
```

## 12. The order of building (dotted: only if you keep using it)

```mermaid
flowchart TD
    P0["0. Tester"] --> P1["1. Idea workflow"]
    P1 --> P2["2. Local dashboard"]
    P2 --> S(["Main stopping point: the question is answered"])
    S -.-> P3["3. Daily run"]
    S -.-> P4["4. Agents and loop, optional"]
    S -.-> P5["5. Pairs and trend checkers"]
    S -.-> P6["6a. Portfolio"]
    P3 -.-> P7["6b. Daily report"]
```

## 13. The old notebooks: ideas and mistakes are used, no code

```mermaid
flowchart LR
    N1["1. Pairs trading"] --> U1["Phase 5: its bookkeeping mistake becomes a test"]
    N1 --> U2["Phase 5: the pairs idea and the chart of the gap"]
    N2["2. Bollinger and RSI"] --> U3["Phase 1: the planted tuned idea"]
    N2 --> U4["Phase 1: BBRSI, the first real idea"]
    N3["3. Other strategies and predictions"] --> U5["Phase 5: the trend idea"]
    N4["4. Investing and portfolios"] --> U6["Phase 6: layout of the portfolio file"]
    N5["5. News, data and tools"] --> U7["Phase 6: news feeds for the daily report"]
```

## 14. The old notebooks: what is left out

```mermaid
flowchart LR
    N1["1. Pairs trading"] --> X1["Dutch pairs: later, if Dutch prices are found"]
    N2["2. Bollinger and RSI"] --> X2["Tuned settings, hourly prices"]
    N3["3. Other strategies and predictions"] --> X3["Machine learning, forecasts, trading within the day"]
    N4["4. Investing and portfolios"] --> X4["Fair-value estimates, random mixes of shares"]
    N5["5. News, data and tools"] --> X5["News scores, company accounts, Telegram"]
```

## 15. Freqtrade: the shape is taken, the code is not

```mermaid
flowchart LR
    F["Freqtrade, a crypto trading bot"] --> T1["Taken: a strategy is one small file"]
    F --> T2["Taken: the check for using the future"]
    F --> T3["Taken: its cheating strategies, as planted cheats"]
    F --> T4["Taken: fake money and a web page"]
    F -.-> X1["Not taken: the code, built around crypto exchanges"]
    F -.-> X2["Not taken: free tuning of settings"]
    F -.-> X3["Not taken: real trading"]
```

```mermaid
flowchart TD
    S1["Strategy file: BBRSI"] --> T["Our tester: prices, next-day trades, costs, record"]
    S2["Strategy file: pairs"] --> T
    S3["Strategy file: trend"] --> T
    T --> W["Idea workflow: lock, final test, verdict"]
```

## 16. What can go wrong, and the answer

```mermaid
flowchart LR
    R1["A buy rule looks good only because the market rose"] --> F1["Dip and trend ideas are counted against holding"]
    R2["Tuning and scoring on the same prices"] --> F2["Newer prices open once, for a locked idea"]
    R3["Many tries: one passes by luck"] --> F3["Every try is counted; the limit for luck gets stricter"]
    R4["Tomorrow's price used today"] --> F4["A signal is traded the next day"]
    R5["A sale booked as profit"] --> F5["Both shares are booked; small trades are checked by hand"]
    R6["A spin-off looks like a price crash: AT&T 2022, FedEx 2026"] --> F6["Prices are corrected; both dates are checked by a program"]
    R7["Corrected old prices change after each new dividend"] --> F7["The daily run downloads the whole history again"]
    R8["Alpaca stops or changes"] --> F8["Prices are saved once; another source can take its place"]
    R9["Portfolio or amounts end up on GitHub"] --> F9["They sit outside the repository; the app refuses them inside"]
    R10["Real shares behave differently from invented ones"] --> F10["Accepted: planted ideas test the workflow, not the market"]
```

## 17. Still open, and when it is settled

```mermaid
flowchart LR
    Q1["Does a ready tool for shares already do the tester's job?"] --> W0["Before Phase 0: one hour"]
    Q2["Which prices does Alpaca's free plan give?"] --> W1["The first download, end of Phase 0"]
    Q3["Is Alpaca's correction right for AT&T and FedEx?"] --> W1
    Q4["How many trades does BBRSI make? 30 are needed"] --> W2["First job of Phase 1, on invented prices"]
    Q5["Does counting against holding work, and how often does a good dip idea pass?"] --> W2
    Q6["Does the planted tuned idea fail, as it must?"] --> W3["Phase 1"]
    Q7["Prices for shares Alpaca does not have, such as Dutch ones"] --> W4["Before Phase 6"]
    Q8["Which news source may be used, and is it free?"] --> W4
    Q9["Were these US pairs ever tried outside the old notebooks?"] --> W5["No date set"]
```
