"""What an idea's page shows for each kind: the fields of its tables, its summary and its list of
trades, and the labels a kind changes. A card of no kind listed here is a dip idea's.
"""

from app import words

TRY_FIELDS = {
    "dip": ("try_number", "day", "settings", "trades", "above_holding", "outcome"),
    "pairs": ("try_number", "day", "settings", "trades", "profit", "outcome"),
}
FINAL_FIELDS = {
    "dip": (
        "verdict",
        "trades",
        "above_holding",
        "above_holding_costs_doubled",
        "holding",
        "luck",
        "limit",
    ),
    "pairs": ("verdict", "trades", "profit", "profit_costs_doubled", "luck", "limit"),
}
SUMMARY_TRY_FIELDS = {
    "dip": ("try_number", "trades", "above_holding", "outcome"),
    "pairs": ("try_number", "trades", "profit", "outcome"),
}
TRADE_FIELDS = {
    "dip": ("share", "bought", "bought_at", "sold", "sold_at", "profit"),
    "pairs": ("share", "side", "bought", "bought_at", "sold", "sold_at", "profit"),
}
LABELS = {
    "pairs": {
        "trades": "Pairs",
        "profit": "Profit after costs",
        "profit_costs_doubled": "Profit, costs doubled",
    },
}


def kind(card):
    """The card's kind when a table lists its fields, else dip."""
    # a kind that is not text (a list, say) is no kind the page knows, and cannot be a key
    if isinstance(card.get("kind"), str) and card["kind"] in TRY_FIELDS:
        return card["kind"]
    return "dip"


def labels(card):
    """The page's labels, with the card's kind's own labels over them."""
    return {**words.LABELS, **LABELS.get(kind(card), {})}
