# Test cases

Each case is written here before it's automated, so a test checks a requirement and not just whatever the page happens to do.

| Workbook | What it covers |
|---|---|
| [`toolshop_test_cases.xlsx`](toolshop_test_cases.xlsx) | Home page and customer login |
| [`google_login_test_cases.xlsx`](google_login_test_cases.xlsx) | Toolshop's side of Google login |

GitHub can't preview Excel files, so download a workbook to read it in full. This is what one case looks like.

## Example: TC-UI-LOGIN-015

| Field | Value |
|---|---|
| **What is checked** | Customer can still log in after 2 wrong passwords |
| **Type and priority** | Boundary, P2 |
| **Acceptance criterion** | AC-16: account is not locked before 3 wrong passwords |
| **Preconditions** | A new customer is registered for this test. User is logged out |
| **Steps** | 1. Log in with the right email and a wrong password. "Invalid email or password" is shown.<br>2. Do the same again. The same message is shown.<br>3. Log in with the right password. |
| **Expected result** | User is logged in and the account menu is shown |
| **Automated by** | [`test_customer_can_login_after_two_wrong_passwords`](../tests/ui/test_user_login.py) |

In the workbook, every action and every check has its own row, so the steps can be turned into code one by one.

## What's in a workbook

| Sheet | What it holds |
|---|---|
| How to Use | Instructions, and rules for tests that are easy to automate |
| AC Coverage | Acceptance criteria, and which test cases cover each one |
| Login_Feature | One row per test case |
| Test Steps | One row per action or check |
| Locators | Buttons, fields and messages, and how to find them on the page |
| Test Data | Named values such as `{wrongPassword}`. Login passwords from `.env` are never stored here |
| Lists | The choices used in the dropdowns |

## Rules

- **IDs** look like `TC-UI-LOGIN-015`: the layer (`UI`, `API` or `E2E`), the feature and a number. An ID is never changed or reused, and numbers carry on from one workbook to the next.
- **Priority** is P1 (high), P2 (medium) or P3 (low), the same as the `p1`, `p2` or `p3` marker on the automated test.
- **Automation status** is Not started, In progress, Automated, Blocked or Not needed. It becomes Automated only when the test is in the code.
- **Edit in Excel only.** Saving from a VS Code spreadsheet viewer removes the dropdowns, colours and notes.

## Link to the code

The automated test carries the same ID:

```python
@pytest.mark.tc("TC-UI-LOGIN-015")
def test_customer_can_login_after_two_wrong_passwords(page: Page, new_customer): ...
```

When a case is automated, set **Automation status** to Automated and put the test's name in **Script name**.
