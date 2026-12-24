# Toolshop Automation

![CI](https://github.com/DipakBist08/toolshop-automation/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)

Automated UI and API tests for [Toolshop](https://practicesoftwaretesting.com), a practice e-commerce app, written in Python with Playwright and pytest.

I built this as a portfolio project to show how I'd set up test automation on a real team: tests split into clear layers, API and UI tests working together, checks on every pull request, and a report that anyone can open without running anything.

> Work in progress. This README describes the finished design; see [Status](#status) for what exists today.

**Live report (once the nightly workflow is in place):** https://DipakBist08.github.io/toolshop-automation/

## What's covered

- UI flows: login, product search, cart, checkout, contact form and the admin panel
- API tests against Toolshop's documented REST API
- Hybrid tests that create data through the API and then check it in the browser
- Admin vs customer permissions
- Chromium, Firefox and WebKit, with tests running in parallel
- Screenshot, video and Playwright trace saved for every failed test
- Allure report published to GitHub Pages after each nightly run

## Why Toolshop?

Most practice sites give you a UI or an API. Toolshop gives you both, and they're connected. You can do something on screen and watch the API call in the network tab, or call the API and see the result in the UI. That makes it a good fit for hybrid tests.

It also ships a deliberately buggy version, so I can point the suite at it and show what the tests actually catch.

The API docs are here: https://api.practicesoftwaretesting.com/api/documentation

## Quick start

You need **Python 3.11+** and Git.

```bash
git clone https://github.com/DipakBist08/toolshop-automation.git
cd toolshop-automation

python -m venv venv
source venv/bin/activate         # Windows: venv\Scripts\activate

pip install -r requirements.txt
playwright install

cp .env.example .env             # Windows: copy .env.example .env
# then fill in the values in .env

pytest -m smoke
```

If the smoke tests pass, you're set up.

## Running tests

```bash
pytest                          # everything
pytest tests/api                # API tests only (no browser needed)
pytest tests/ui                 # UI tests only
pytest -m smoke                 # quick check
pytest -m "regression and not e2e"

pytest --headed --slowmo 500    # watch the browser, slowed down
pytest --browser firefox
pytest -n auto                  # parallel

pytest tests/ui/test_login.py -k "wrong_password" -v
```

To step through a test in the Playwright Inspector:

```bash
PWDEBUG=1 pytest -s tests/ui/test_login.py
# PowerShell: $env:PWDEBUG=1; pytest -s tests/ui/test_login.py
```

## Project structure

This is the planned layout. Some of these files don't exist yet.

```
toolshop-automation/
├── .github/
│   ├── workflows/
│   │   ├── ci.yml          # lint + smoke tests on every push and PR
│   │   └── nightly.yml     # full run on all browsers, publishes the report
│   └── pull_request_template.md
├── config/
│   └── settings.py         # reads .env (URLs, accounts, timeouts)
├── src/
│   ├── pages/              # page objects: locators and page actions
│   ├── components/         # shared parts, like the nav bar
│   ├── api/                # API clients: one per resource
│   ├── models/             # expected API response shapes (pydantic)
│   ├── data/               # test data builders (Faker)
│   └── utils/
├── tests/
│   ├── conftest.py         # shared fixtures
│   ├── ui/
│   ├── api/
│   └── e2e/                # API setup + UI check
├── test_data/              # fixed data: boundary values, special characters
├── test_cases/             # written test cases, one CSV per feature, with IDs
├── docs/
│   ├── test_plan.md
│   └── bug_reports/
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml # runs ruff before each commit
├── pyproject.toml          # pytest settings
└── requirements.txt
```

`venv/`, `.env`, `.auth/`, `reports/` and `test-results/` are git-ignored.

## How it fits together

Tests don't know about locators or URLs. A test says *what* should happen. Page objects in `src/pages` know *how* to do it in the browser, and API clients in `src/api` know how to do it over HTTP. URLs and test accounts come from `.env` through `config/settings.py`.

The payoff: when a locator changes on the site, I fix it in one page object instead of hunting through every test.

Fixtures in `conftest.py` handle setup and cleanup. The API connection is opened once per run. Each role (admin, customer) logs in once and its session is saved in `.auth/`, so most UI tests skip the login screen.

Every test creates its own data with a unique email or name. The site is public and shared, so tests can't rely on data someone else might change.

A hybrid test looks like this:

```python
@pytest.mark.e2e
@pytest.mark.tc("TC-E2E-CHECKOUT-001")
def test_item_added_by_api_shows_in_ui_cart(customer_page, cart_api, product_id):
    cart_api.add_item(product_id, quantity=1)  # fast setup through the API
    cart = CartPage(customer_page).open()
    cart.expect_item_count(1)  # check what the user sees
```

## Configuration

Copy `.env.example` to `.env` and fill it in:

```
BASE_URL=https://practicesoftwaretesting.com
API_URL=
CUSTOMER_EMAIL=
CUSTOMER_PASSWORD=
ADMIN_EMAIL=
ADMIN_PASSWORD=
```

The default test accounts are listed in Toolshop's own documentation. Keep them in `.env`, not in the code.

To run against the buggy version, change `BASE_URL` and `API_URL` to the buggy version's addresses. Nothing else changes.

## pytest settings

These live in `pyproject.toml`:

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
addopts = "--strict-markers"
markers = [
  "smoke: quick check that the build can be tested",
  "regression: full suite",
  "ui: browser tests",
  "api: API-only tests",
  "e2e: API setup + UI check",
  "tc(id): test case ID from test_cases/",
]
```

`pythonpath = ["."]` is the one that's easy to forget. Without it, `from src.pages...` fails with `ModuleNotFoundError: No module named 'src'`.

`--strict-markers` means a typo like `@pytest.mark.smok` stops the run, instead of quietly leaving that test out of the smoke suite.

## Reports

The nightly run publishes an Allure report to GitHub Pages (link at the top).

To build it locally you need the Allure CLI. Allure 2 needs Java; Allure 3 (`npm install -g allure`) only needs Node.js.

```bash
pytest --alluredir reports/allure-results --clean-alluredir
allure serve reports/allure-results
```

When a test fails, its screenshot, video and trace end up in `test-results/`. The trace is the most useful one: it shows every action, a snapshot of the page at each step, and the network calls.

```bash
playwright show-trace test-results/<test-folder>/trace.zip
```

You can also drop the zip into https://trace.playwright.dev.

## CI

- **ci.yml** runs on every push and pull request to `main` and `dev`: ruff first, then the smoke tests on Chromium. If a test fails, the trace, video and screenshot are uploaded so I can see what happened.
- **nightly.yml** (planned) runs every night, or by hand from the Actions tab. It runs the full suite on Chromium, Firefox and WebKit, then builds the Allure report (with history from previous runs) and publishes it to the `gh-pages` branch.

Settings the workflows need (Settings → Secrets and variables → Actions):

- Variables: `BASE_URL`, `API_URL`
- Secrets: `CUSTOMER_EMAIL`, `CUSTOMER_PASSWORD`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`

GitHub Pages serves the report from the `gh-pages` branch (Settings → Pages → Deploy from a branch → `gh-pages`).

## Conventions

- One behaviour per test, and the test name says what it checks: `test_login_fails_with_wrong_password`
- Locators only live in page objects. I prefer test IDs, then role/label/text, then stable CSS. No long XPaths.
- No `time.sleep()`. Playwright waits on its own, and `expect()` covers the rest.
- Tests don't depend on each other or on run order.
- Check real results (the saved value, the message, the API response), not just that a page loaded.
- Retries are a last resort. A flaky test gets fixed, not hidden.
- `pre-commit` runs ruff before every commit.

## Test case IDs

Every automated test carries an ID like `TC-UI-LOGIN-002` or `TC-API-PRODUCTS-003`, in the format `TC-<layer>-<feature>-<number>`. IDs don't change once given.

The full list is in [`test_cases/`](test_cases/), one CSV file per feature, with steps, expected results and the test function that automates each case. Bugs found on the buggy version are written up in [`docs/bug_reports/`](docs/bug_reports/).

## Status

- [ ] Skeleton, settings and a smoke test for login
- [ ] Page objects for search → product → cart → checkout
- [ ] API clients and tests, including auth and negative cases
- [ ] Hybrid end-to-end tests
- [ ] Admin vs customer permission tests
- [ ] `ci.yml` on pull requests
- [ ] `nightly.yml` with all browsers, parallel
- [ ] Allure report on GitHub Pages
- [ ] Run against the buggy version and write up the bugs
- [ ] Test plan and full test case list

## If something breaks

**`ModuleNotFoundError: No module named 'src'`**
Run `pytest` from the project root, and check `pythonpath = ["."]` is in `pyproject.toml`.

**`BrowserType.launch: Executable doesn't exist at ...`**
The browsers aren't installed. Run `playwright install`.

**`'smok' not found in markers configuration option`**
There's a typo in a marker, or a new marker hasn't been added to `pyproject.toml`.

**PowerShell won't run `Activate.ps1`**
Use Command Prompt and run `venv\Scripts\activate.bat` instead.

**Passes locally, fails in CI**
Check the repository secrets are set, then download the trace from the failed run and open it.

## Credits

Toolshop is made by [Testsmith](https://github.com/testsmith-io/practice-software-testing) as a free app for practising testing. This project isn't connected to them, and it doesn't run any load tests against the public site.

## Author

Dipak Bist, QA Engineer
[Portfolio](https://dipakbist.com.np) · [Blog](https://blog.dipakbist.com.np) · [LinkedIn](https://www.linkedin.com/in/dipakbist) · [GitHub](https://github.com/DipakBist08)