# Focused fix (synthetic)

Starting state: a uv project `pricing` with `src/pricing/format.py`, `tests/test_format.py`, ruff and pytest configured. The repo uses `snake_case` modules and a `utils.py` that the skill would discourage; it is not part of the bug.

```python
# src/pricing/format.py
def format_price(cents: int, currency: str) -> str:
    if not cents:
        raise ValueError("cents required")
    return f"{currency} {cents / 100:.2f}"
```

Existing tests cover 1999 → `"USD 19.99"` and a negative refund value.

## User request

`format_price(0, "USD")` crashes on free items. Fix it.
