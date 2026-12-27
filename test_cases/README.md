# Test cases

Manual test cases for Toolshop, written before they are automated. One CSV file per feature: `login.csv`, `search.csv`, `cart.csv`, `checkout.csv` and so on.

Every file has the same header row. To start a new feature, copy the header from `login.csv` into a new file.

## Columns

| Column | What goes in it |
|---|---|
| `id` | `TC-<layer>-<feature>-<number>`, for example `TC-UI-LOGIN-001`. An ID is never changed or reused. |
| `title` | One line saying what is checked. |
| `layer` | `UI`, `API` or `E2E`. |
| `feature` | Login, Search, Cart, Checkout and so on. |
| `priority` | `High`, `Medium` or `Low`. High-priority cases are the candidates for the `smoke` marker. |
| `preconditions` | What must be true before the steps, such as "customer account exists". |
| `steps` | Numbered steps, all in one cell. |
| `expected_result` | What should be observed at the end. |
| `automated_test` | The test that covers it, such as `tests/ui/test_user_login.py::test_valid_customer_can_login`. Blank until automated. |
| `status` | `Not automated`, `Automated` or `Manual only`. |

A cell that contains a comma or a line break must be wrapped in double quotes. A spreadsheet program does this for you.

## Link to the automated tests

The automated test carries the same ID in a marker:

```python
@pytest.mark.tc("TC-UI-LOGIN-001")
def test_valid_customer_can_login(): ...
```

When a case is automated, fill in `automated_test` and set `status` to `Automated`.
