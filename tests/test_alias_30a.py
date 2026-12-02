"""ghee-30a: 'cow ghee' routes to the existing ghee row (FDC Branded 'PURE COW GHEE' identity)."""
from foodscan.classify import classify_items


def test_cow_ghee_and_pure_cow_ghee_route_to_ghee_group2():
    assert classify_items(["cow ghee"]).group == 2
    assert classify_items(["Pure cow ghee"]).group == classify_items(["ghee"]).group == 2


def test_cow_ghee_with_other_items_follows_the_ghee_row():
    assert classify_items(["cow ghee", "wheat flour"]).group == classify_items(["ghee", "wheat flour"]).group
