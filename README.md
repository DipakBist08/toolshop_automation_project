# Toolshop Automation

[![CI](https://github.com/DipakBist08/toolshop_automation_project/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/DipakBist08/toolshop_automation_project/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)

**A hybrid UI and API test automation framework for an online shop, built with Python, Playwright and pytest.**

By Dipak Bist, QA Engineer: [Portfolio](https://dipakbist.com.np) · [Blog](https://blog.dipakbist.com.np) · [LinkedIn](https://www.linkedin.com/in/dipakbist)

[Toolshop](https://practicesoftwaretesting.com) is a practice e-commerce site with a web front end and a REST API. This project tests both together, the way I'd set it up on a real team: the API prepares the data, the browser does what a customer would do, and the API confirms the result.

> [!NOTE]
> **In active development.** The framework and the customer login tests work today. The checkout journey, the API suite and a public test report come next. The [roadmap](#roadmap) shows what is done and what isn't.

## Tools and technology

| Area | Tool | What it does here | Status |
|---|---|---|---|
| Language | Python | All tests and framework code | In use |
| UI testing | Playwright | Opens a real browser, clicks, types and checks what the customer sees | In use |
| API testing | Playwright's API client | Calls Toolshop's REST API without a browser. It creates test customers today, and full API tests come next | In use |
| Test runner | pytest | Finds and runs the tests. Fixtures prepare the data, markers choose what to run | In use |
| Parallel runs | pytest-xdist | Runs several tests at once, so results come back sooner | In use |
| Test design | Excel | Written test cases with steps, data and acceptance criteria, linked to the code by ID | In use |
| Settings and secrets | python-dotenv, GitHub Secrets | Keep addresses and logins out of the code | In use |
| Code quality | Ruff, pre-commit | Find mistakes and format the code before every commit | In use |
| CI/CD | GitHub Actions | Checks every push and pull request to `dev` and `main` | In use |
| AI assistance | Claude Code | Helps draft and review code and documents. I check every change before it's merged | In use |
| Test environment | Docker | Runs a private copy of Toolshop inside CI | Next |
| API response checks | pydantic | Checks that every answer has the right fields and types | Planned |
| Test data | Faker | Makes realistic names and addresses that belong to nobody | Planned |
| Reports | Allure, GitHub Pages | A test report anyone can open in a browser | Planned |

## Hybrid approach: UI and API together

| Type of test | What it proves | Why use it |
|---|---|---|
| **UI** | The page works for a real customer | It's the only way to check what people see and click |
| **API** | The rules, status codes and data behind the page are right | Fast and steady, because no browser is involved |
| **Hybrid** | The screen and the saved data agree | Quick to prepare, and it checks both sides in one test |

### End-to-end workflow

One complete purchase, tested through both layers:

```mermaid
flowchart LR
    A["<b>API</b><br/>Register a customer<br/>and log in"] --> B["<b>API</b><br/>Create a cart and<br/>add a product"] --> C["<b>UI</b><br/>Check out and pay<br/>in the browser"] --> D["<b>UI check</b><br/>Invoice number and<br/>total are shown"] --> E["<b>API check</b><br/>Order is saved with<br/>the right total"]
    classDef api fill:#ddf4ff,stroke:#0969da,color:#1f2328
    classDef ui fill:#dafbe1,stroke:#1a7f37,color:#1f2328
    class A,B,E api
    class C,D ui
```

1. **Prepare through the API.** Register a new customer, log in, create a cart and add a product. This takes a moment instead of a dozen clicks.
2. **Act in the browser.** Open checkout, confirm the address and pay, exactly as a customer would.
3. **Check the screen.** The confirmation shows an invoice number and the right total.
4. **Confirm through the API.** The order is really saved, with the right product, quantity and total.

A test that clicks through everything is slow, and it can fail on a page it isn't even about. This way the browser only does the part that matters, and the last step catches a mistake that a good-looking confirmation page would hide.

Creating customers through the API already works, and the login tests use it. The cart, the checkout and the final API check are on the [roadmap](#roadmap).

### The same idea, working today

The API creates a customer nobody else is using, and the browser logs in as that customer:

```python
@pytest.mark.ui
@pytest.mark.p2
@pytest.mark.tc("TC-UI-LOGIN-015")
def test_customer_can_login_after_two_wrong_passwords(page: Page, new_customer):
    login_page = LoginPage(page)
    account_page = AccountPage(page)

    # The account locks at 3 wrong passwords, so 2 must not lock it
    for _ in range(2):
        login_page.open()
        login_page.login(new_customer["email"], "WrongPass123!")
        expect(login_page.invalid_login_error).to_be_visible()

    login_page.open()
    login_page.login(new_customer["email"], new_customer["password"])
    expect(account_page.account_dropdown).to_be_visible()
```

`new_customer` is a [fixture](tests/ui/conftest.py) that registers the customer through the REST API. `LoginPage` and `AccountPage` are [page objects](src/pages/) that know where the fields and buttons are.

## CI/CD

**CI (continuous integration)** means every change is checked automatically before it's merged. **CD (continuous delivery)** means the result is published automatically. This is a test project, so what gets published is the test report.

```mermaid
flowchart LR
    A["Commit<br/>Ruff checks the code"] --> B["Pull request<br/>into dev"] --> C["GitHub Actions<br/>code checks"] --> D["Smoke tests<br/>on a private Toolshop<br/>in Docker"] --> E["Merge"] --> F["Nightly run<br/>on three browsers"] --> G["Public<br/>Allure report"]
    classDef next stroke-dasharray:5 5
    class D,F,G next
```

Solid boxes work today. Dashed boxes come next.

| Stage | What happens | Status |
|---|---|---|
| Before a commit | pre-commit runs Ruff on the changed files | Working |
| Every push and pull request to `dev` and `main` | [GitHub Actions](.github/workflows/ci.yml) checks the code for mistakes and formatting | Working |
| Every pull request | Smoke tests run in a browser. A failed test saves its trace, video and screenshot | Next |
| Every night | UI, API and end-to-end tests run on Chromium, Firefox and WebKit | Planned |
| After the nightly run | The Allure report is published on GitHub Pages | Planned |

**Why Docker comes next:** the public site has a bot check that stops GitHub's servers from opening it. Instead of trying to get round that, the workflow will start its own private copy of Toolshop, test it and throw it away. Until then the browser tests run on my machine.

## Best practices

- **Page objects:** every locator lives in one place, so a change on the site means one fix.
- **Independent tests:** each test starts in a fresh browser session and can run alone, in any order or in parallel.
- **Own test data:** when a test needs a customer nobody else can touch, it registers one through the API.
- **No fixed waits:** Playwright's `expect()` keeps checking until the page is ready.
- **Traceability:** every automated test carries the ID of its [written test case](test_cases/).
- **Priority first:** high-priority tests start first, so the worst problems show up early.
- **Secrets stay out of Git:** logins come from `.env` on my machine and from GitHub Secrets in CI.
- **Small pull requests:** each feature gets its own branch, goes into `dev`, then into `main`.
- **Fix flaky tests, don't hide them:** automatic retries are a last resort.

The [test plan](docs/test_plan.md) has the full approach: what gets tested first and why, every practice with its reason, test data, environments and what "finished" means.

## Roadmap

| Step | What it adds | Status |
|---|---|---|
| 1 | Framework, settings, page objects and customer login tests | Done |
| 2 | Private Toolshop in Docker, so smoke tests run on every pull request | Next |
| 3 | API tests with response checks, including refused and invalid requests | Planned |
| 4 | Search, product, cart and checkout in the browser | Planned |
| 5 | Admin and customer permission tests, in the browser and the API | Planned |
| 6 | End-to-end purchase with the hybrid workflow above | Planned |
| 7 | Nightly run on three browsers, with a public Allure report | Planned |
| 8 | Tests for Toolshop's deliberately buggy version, with written bug reports | Planned |

## Problems found so far

Writing the Google login cases already turned up problems on the live site. These two were confirmed on 28/12/2026:

- **Cancelling at Google shows a "Server Error" page.** The customer should go back to the login page (TC-UI-LOGIN-039).
- **The registration page has no Google option**, although Toolshop's own [user story](https://github.com/testsmith-io/practice-software-testing/blob/main/sprint5-with-bugs/testSessions/userStories/us3288-registration-google.md) asks for one (TC-UI-LOGIN-046).

## Run it yourself

You need Python 3.11 or newer, and Git.

```bash
git clone https://github.com/DipakBist08/toolshop_automation_project.git
cd toolshop_automation_project

python -m venv venv
source venv/bin/activate         # Windows: venv\Scripts\activate

pip install -r requirements.txt
playwright install chromium

cp .env.example .env             # Windows: copy .env.example .env
# fill in the settings below, then:
pytest -m smoke
```

| Setting in `.env` | What to put in it |
|---|---|
| `BASE_URL` | `https://practicesoftwaretesting.com` |
| `API_URL` | `https://api.practicesoftwaretesting.com` |
| `CUSTOMER_WORKING_EMAIL`, `CUSTOMER_WORKING_PASSWORD` | A customer who can log in |
| `CUSTOMER_LOCKED_EMAIL`, `CUSTOMER_LOCKED_PASSWORD` | A different customer, used only by the account lock test |
| `CUSTOMER_INVALID_EMAIL`, `CUSTOMER_INVALID_PASSWORD` | Details that belong to nobody |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | The admin account |

Toolshop lists its demo accounts in its [own README](https://github.com/testsmith-io/practice-software-testing#default-accounts). If a setting is missing, the run stops and names it.

```bash
pytest                               # everything
pytest -m p1                         # high-priority tests only
pytest -n 5                          # five tests at a time
pytest --headed --slowmo 500         # watch the browser, slowed down
pytest --tracing retain-on-failure   # keep a trace of every failed test
playwright show-trace test-results/<test-folder>/trace.zip
```

<details>
<summary>If something breaks</summary>

| Message | What to do |
|---|---|
| `Missing setting: ...` | Add that name to `.env` |
| `ModuleNotFoundError: No module named 'src'` | Run `pytest` from the project's main folder |
| `Executable doesn't exist at ...` | The browser isn't installed. Run `playwright install chromium` |
| `'...' not found in markers configuration option` | There's a typo in a marker, or it's missing from `pyproject.toml` |
| PowerShell won't run `Activate.ps1` | Use Command Prompt and run `venv\Scripts\activate.bat` |

</details>

## Project structure

Folders marked with a step are still empty or not created yet.

```
toolshop_automation_project/
├── .github/workflows/ci.yml   # checks every push and pull request
├── config/settings.py         # addresses and accounts, read from .env
├── docs/test_plan.md          # the full approach
├── src/
│   ├── pages/                 # page objects: locators and page actions
│   ├── api/                   # API clients (step 3)
│   ├── models/                # what a correct API answer looks like (step 3)
│   ├── data/                  # test data builders (step 3)
│   └── components/            # parts shared by many pages, like the menu (step 4)
├── test_cases/                # written test cases in Excel
├── tests/
│   ├── conftest.py            # shared fixtures and priority order
│   ├── ui/                    # browser tests
│   ├── api/                   # API tests (step 3)
│   └── e2e/                   # end-to-end tests (step 6)
├── pyproject.toml             # pytest settings and markers
└── requirements.txt           # exact package versions
```

## Credits

Toolshop is made by [Testsmith](https://github.com/testsmith-io/practice-software-testing). I use it for private, non-commercial practice under its licence. This project isn't connected to Testsmith and never runs load tests against the public site.
