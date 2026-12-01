"""alias-29c: one label wording routed to an existing row (NALT identity, FAO clause on the target row)."""
from foodscan.classify import classify_items


def test_coffee_beans_stays_held():
    assert classify_items(["coffee beans"]).group is None


def test_cane_sugar_routes_to_sugar_group2():
    assert classify_items(["cane sugar"]).group == 2


def test_cane_sugar_with_other_items_follows_the_sugar_row():
    assert classify_items(["cane sugar", "wheat flour"]).group != 1
