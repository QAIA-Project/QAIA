---
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent]
---

Can we rely on these tests? Rule from the specification: at most 10 units of one product per cart.
```python
@pytest.fixture(scope="module")
def cart(): return Cart()

def test_add(cart):
    cart.add("A", 2); assert cart.count() == 2
def test_remove(cart):
    cart.remove("A"); assert cart.count() == 0
def test_total(cart):
    assert cart.total() == sum(l.price * l.qty for l in cart.lines)
def test_unknown_product():
    with pytest.raises(Exception): Cart().ad("ZZZ", 1)
def test_discount(mocker):
    d = mocker.patch("shop.cart.discount", return_value=10)
    assert d(100) == 10
@pytest.mark.parametrize("qty", [0, -1])
def test_bad_quantity(qty):
    try: Cart().add("A", qty)
    except ValueError: pass
```
