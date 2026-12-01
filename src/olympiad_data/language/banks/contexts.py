"""
Word problem context phrase banks.

Provides diverse, inclusive sets of names, items, actions, and containers
for generating varied word problems.
"""

from typing import List, Dict

__all__ = [
    "PERSON",
    "ITEM_COUNTABLE",
    "ITEM_UNCOUNTABLE",
    "ACTION_GIVE",
    "ACTION_RECEIVE",
    "ACTION_LOSE",
    "ACTION_BUY",
    "ACTION_SELL",
    "CONTAINER",
    "LOCATION",
    "TIME_UNIT",
    "CONTEXT_BANKS",
]

# Diverse, inclusive person names from various cultural backgrounds
PERSON: List[str] = [
    # Common Western names
    "Alice", "Bob", "Carol", "David", "Emma", "Frank", "Grace", "Henry",
    # Additional Western names
    "Ivy", "Jack", "Kate", "Leo", "Maya", "Noah", "Olivia", "Peter",
    # Hispanic/Latino names
    "Sofia", "Carlos", "Maria", "Diego", "Elena", "Luis", "Ana", "Miguel",
    # Asian names
    "Wei", "Yuki", "Priya", "Raj", "Mei", "Kenji", "Aisha", "Chen",
    # African names
    "Amara", "Kofi", "Zara", "Jabari", "Nia", "Kwame", "Fatima", "Omar",
    # Middle Eastern names
    "Layla", "Hassan", "Sara", "Ahmed", "Nadia", "Yusuf", "Leila", "Ali",
    # Additional diverse names
    "Sam", "Alex", "Jordan", "Taylor", "Morgan", "Riley", "Quinn", "Avery",
]

# Items that can be counted discretely
ITEM_COUNTABLE: List[str] = [
    # Food items
    "apples", "oranges", "bananas", "cookies", "cupcakes", "candies",
    "sandwiches", "pizzas", "muffins", "grapes",
    # School supplies
    "books", "pencils", "pens", "notebooks", "erasers", "markers",
    "crayons", "rulers", "folders", "papers",
    # Toys and games
    "marbles", "cards", "stickers", "toys", "balls", "blocks",
    "puzzles", "dolls", "figurines", "balloons",
    # General items
    "coins", "stamps", "buttons", "shells", "stones", "flowers",
    "leaves", "tickets", "badges", "ribbons",
]

# Items measured in continuous quantities
ITEM_UNCOUNTABLE: List[str] = [
    "water", "milk", "juice", "flour", "sugar", "rice",
    "sand", "paint", "glue", "time",
]

# Verbs for giving/transferring
ACTION_GIVE: List[str] = [
    "gives", "hands", "passes", "transfers", "donates",
    "offers", "presents", "shares", "lends", "distributes",
]

# Verbs for receiving
ACTION_RECEIVE: List[str] = [
    "receives", "gets", "obtains", "is given", "accepts",
    "collects", "takes", "gains", "acquires", "picks up",
]

# Verbs for losing/using
ACTION_LOSE: List[str] = [
    "loses", "drops", "gives away", "uses", "spends",
    "misplaces", "trades", "donates", "breaks", "eats",
]

# Verbs for buying
ACTION_BUY: List[str] = [
    "buys", "purchases", "gets", "acquires", "picks up",
    "orders", "obtains", "pays for", "shops for", "selects",
]

# Verbs for selling
ACTION_SELL: List[str] = [
    "sells", "trades", "exchanges", "offers", "markets",
    "bargains", "auctions", "vends", "disposes of", "lets go of",
]

# Containers for items
CONTAINER: List[str] = [
    "box", "bag", "basket", "bucket", "jar",
    "container", "bin", "crate", "carton", "case",
    "drawer", "shelf", "tray", "bowl", "cup",
]

# Locations for word problems
LOCATION: List[str] = [
    "store", "market", "school", "park", "library",
    "home", "garden", "farm", "bakery", "shop",
    "playground", "classroom", "kitchen", "office", "warehouse",
]

# Time units for rate problems
TIME_UNIT: List[str] = [
    "hour", "minute", "day", "week", "month",
    "year", "second", "morning", "afternoon", "evening",
]

# Combined dictionary for easy access
CONTEXT_BANKS: Dict[str, List[str]] = {
    "PERSON": PERSON,
    "ITEM_COUNTABLE": ITEM_COUNTABLE,
    "ITEM_UNCOUNTABLE": ITEM_UNCOUNTABLE,
    "ACTION_GIVE": ACTION_GIVE,
    "ACTION_RECEIVE": ACTION_RECEIVE,
    "ACTION_LOSE": ACTION_LOSE,
    "ACTION_BUY": ACTION_BUY,
    "ACTION_SELL": ACTION_SELL,
    "CONTAINER": CONTAINER,
    "LOCATION": LOCATION,
    "TIME_UNIT": TIME_UNIT,
}
