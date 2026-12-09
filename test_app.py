"""Tests for the Quick Sort. sorted() is used ONLY here, to check answers."""
import random
from app import quick_sort_steps, packing_score

def make(label, w, f, p):
    item = {"label": label, "weight_kg": w, "fragility": f, "priority": p}
    item["score"] = packing_score(item)
    return item

def check(items):
    result, steps = quick_sort_steps(items)
    expected = sorted([it["score"] for it in items], reverse=True)
    assert [it["score"] for it in result] == expected
    assert len(result) == len(items) and len(steps) > 0

def test_typical():        check([make("A", 10, 2, 5), make("B", 3, 5, 1), make("C", 20, 1, 3)])
def test_single_item():    check([make("Only", 5, 3, 3)])
def test_all_equal():      check([make(str(n), 10, 3, 3) for n in range(6)])
def test_already_sorted(): check([make(str(n), 1, 1, 5 - n) for n in range(5)])
def test_reverse_sorted(): check([make(str(n), 1, 1, n + 1) for n in range(5)])
def test_random_many():
    for _ in range(200):
        check([make(str(n), random.uniform(1, 30), random.randint(1, 5), random.randint(1, 5))
               for n in range(random.randint(1, 15))])
def test_input_not_mutated():
    items = [make("A", 1, 1, 1), make("B", 1, 1, 5)]
    quick_sort_steps(items)
    assert items[0]["label"] == "A"

if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
