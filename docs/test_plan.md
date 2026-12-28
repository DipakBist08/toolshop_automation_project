# Test plan and approach

This is the full approach behind the project: what gets tested, how the framework is built, which practices it follows and what each step adds. For the short version, read the [README](../README.md).

Every practice below names the **step** that brings it in. Step 1 is finished. The [roadmap](../README.md#roadmap) in the README is the only place that tracks which steps are done, so the two files can't disagree.

## 1. Goal

After every change, the finished suite should answer three questions quickly:

1. Can a customer still log in, find a product and buy it?
2. Can anyone see or do something they shouldn't?
3. Does the API still give the right answers in the right format?

A small suite that people trust beats a big one they ignore, so every test has to check something a customer or the business would care about.

## 2. Scope

**In scope:** login and registration, search, filters and sorting, product page, cart, checkout and payment, invoices, contact form, admin pages, and the REST API behind them.

**Out of scope:**

| Not tested | Reason |
|---|---|
| Load and stress | The public site is shared by many people. Load tests would get in their way |
| Google's own sign-in pages | They belong to Google, which can block automated logins. Only Toolshop's side is tested |
| The mobile app and the GraphQL API | The web shop and its REST API come first |
| Password guessing and getting round bot protection | Not acceptable on a site I don't own |

## 3. Priority by risk

Priority comes from one question: how bad is it if this breaks and nobody notices?

| Area | What could go wrong | Priority | Checked by |
|---|---|---|---|
| Login and sessions | The wrong person gets in, or a customer is locked out | P1 | UI, API |
| Cart, checkout and payment | A customer can't buy, or pays the wrong amount | P1 | API, UI, end-to-end |
| Permissions | A customer reaches admin pages or someone else's invoices | P1 | API, UI |
| Search, filters and product page | A customer can't find what the shop sells | P2 | API, UI |
| Registration and profile | New customers can't join or change their details | P2 | API, UI |
| Contact form | A message is lost | P3 | UI |
| Favourites and product comparison | An inconvenience, not a lost sale | P3 | API, or by hand |

## 4. Test levels

**Test each rule at the lowest level that can prove it.** All the ways a form can be filled in wrongly are quick API checks. That the customer sees the message is one browser test.

| Level | What belongs here | Share |
|---|---|---|
| API (`tests/api`) | Business rules, status codes, permissions, response format, error cases | Most tests |
| UI (`tests/ui`) | What a customer sees and does on one page: forms, messages, navigation | Some |
| End-to-end (`tests/e2e`) | A whole journey, prepared and confirmed through the API | A few |
| By hand | Exploring something new, look and feel, anything that needs a real Google account | When a person sees more than a script |

### The end-to-end workflow in detail

The README shows this workflow as a picture. These are the API calls and pages behind it.

| Step | Layer | What happens | What is checked |
|---|---|---|---|
| 1 | API | `POST /users/register` creates a customer with a full address | Answer is 201 |
| 2 | API | `POST /users/login` gives a login token | A token comes back |
| 3 | API | `POST /carts` creates a cart, then `POST /carts/{id}` adds a product | The cart holds the right product and quantity |
| 4 | UI | The browser opens `/checkout`, already logged in and with that cart | Product, quantity and total are right on screen |
| 5 | UI | The customer confirms the address, pays and places the order | Payment message, then an invoice number |
| 6 | API | `GET /invoices/{invoiceId}` reads the saved order | Same product, quantity and total as on screen |
| 7 | API | A second customer asks for the same invoice | The request is refused |

## 5. Framework design

Each layer has one job and only uses the layers below it.

| Layer | Where | Job | Must not contain |
|---|---|---|---|
| Tests | `tests/` | Say what should happen, then check it | Locators, full web addresses, passwords from `.env` |
| Fixtures | `conftest.py` files | Prepare what a test needs and clean up after it | Checks that belong in a test |
| Page objects | `src/pages/` | Know how to do something in the browser | Checks, test data |
| Page parts | `src/components/` | Parts shared by many pages, such as the menu | Anything specific to one page |
| API clients | `src/api/` | Know how to do something over HTTP, one class per resource | Checks, test data |
| Response models | `src/models/` | Describe what a correct API answer looks like | Logic |
| Data builders | `src/data/` | Make unique, realistic test data | Real people's details |
| Settings | `config/settings.py` | Read addresses and accounts from one place | Default passwords |

- **Checks stay in the tests.** A page object can fill in a form and find a message, but the test decides what's right. Anyone reading a test can see exactly what it proves.
- **Pages are built from parts, not from one big base class.** A shared base class tends to grow until everything depends on it.

## 6. Best practices

### Test design

| Practice | Why | How it's done here | Step |
|---|---|---|---|
| Write the case before the code | The test checks a requirement, not whatever the page happens to do | Excel workbooks in [`test_cases/`](../test_cases/) with acceptance criteria | 1 |
| One behaviour per test | A failure points to one cause | The name says it: `test_password_is_case_sensitive` | 1 |
| A fixed ID for every test | Links the code, the written case, the report and the bug | `@pytest.mark.tc("TC-UI-LOGIN-001")`, never changed or reused | 1 |
| Test the edges | Many bugs hide at the limits | Two wrong passwords must not lock an account, three must | 1 |
| Check results, not clicks | A page that loads can still be wrong | Every test ends by checking a message, a page or saved data | 1 |
| One test, many values | Covers more without copying code | `pytest.mark.parametrize` with readable names | 3 |

### Reliability

| Practice | Why | How it's done here | Step |
|---|---|---|---|
| Independent tests | They can run alone, in any order and in parallel | A new browser session for every test | 1 |
| No fixed waits | A sleep is slow and still fails on a bad day | `expect()` keeps checking until the page is ready | 1 |
| Steady locators | Tests survive a redesign | Toolshop's `data-test` names first, then role, label or text. No XPath | 1 |
| Own test data | Nobody else can change it | A new customer with a unique email, made through the API | 1 |
| Keep evidence of every failure | A failure can be explained without running it again | Trace, video and screenshot | 2 |

### Speed

| Practice | Why | How it's done here | Step |
|---|---|---|---|
| Prepare through the API | Seconds instead of a long list of clicks | Customers today, carts and orders later | 1, 6 |
| Run in parallel | Results come back sooner | `pytest -n 5` | 1 |
| High priority first | The worst problems show up early | A pytest hook sorts tests by `p1`, `p2`, `p3` | 1 |
| Log in through the API | The login form only needs testing once | Get a token and give it to the browser before the page opens. A token lasts about five minutes, so each test gets its own | 5 |

### API testing

| Practice | Why | How it's done here | Step |
|---|---|---|---|
| One client per resource | A changed address is fixed in one place | Classes for users, products, carts and invoices | 3 |
| Check the shape of every answer | A 200 can still carry the wrong data | pydantic models | 3 |
| Test refusals as well as success | Security and good error messages live there | 401 without a login, 403 with the wrong role, 404 for something unknown, 422 for invalid data | 3 |
| Work from the documentation | No guessing | Paths and fields come from Toolshop's [API documentation](https://api.practicesoftwaretesting.com/api/documentation) | 3 |

### Code, secrets and CI

| Practice | Why | How it's done here | Step |
|---|---|---|---|
| Secrets stay out of Git | A public repository is read by everyone | `.env` on my machine, GitHub Secrets in CI | 1 |
| Stop early when a setting is missing | A clear message beats a confusing failure later | `settings.py` names the missing setting | 1 |
| The same checks everywhere | No surprises after a push | Ruff runs before each commit and again in CI | 1 |
| Exact package versions | The same result today and next month | `requirements.txt` | 1 |
| Every change through a pull request | Each change is checked and easy to undo | Feature branch, then `dev`, then `main` | 1 |
| Least privilege | A mistake in CI can't change the repository | The workflow can only read it | 1 |
| Strict markers | A typo stops the run instead of skipping a test | `--strict-markers` in `pyproject.toml` | 1 |
| A private copy of the shop in CI | Clean data, and nobody else using it | Toolshop started with Docker inside the workflow | 2 |

## 7. Test data and accounts

The public site is shared and resets itself every hour, so a test can't rely on anything it didn't create.

| Account | Used for | Rule |
|---|---|---|
| New customer, made by the test | Anything that changes data or uses a wrong password | Created through the API with a unique email |
| Working customer | Simple successful logins | Never use a wrong password with it: three in a row lock it |
| Locked customer | The account lock test only | The test locks the account itself, so it passes even if someone else already locked it |
| Unregistered email | Refused logins | Must never be registered |
| Admin | Admin login and permission tests (step 5) | Only looks, never changes shared data |

- Test emails end in `example.com`, a domain reserved for examples, so no real person gets a message.
- No real names, addresses or cards. Made-up ones come from Faker (step 3).
- Orders can't be deleted through the API. Tests use new data each time instead of relying on a clean-up.

## 8. Environments

| Environment | Used for | Step |
|---|---|---|
| Public site | Running the tests on my machine | 1 |
| A private copy in Docker, started inside GitHub Actions | Every pull request and the nightly run | 2 |
| The buggy version | Finding and describing bugs | 8 |

The first two need nothing but different settings. The buggy version is built differently: its page addresses have another format and it has no cart API. It gets its own small set of tests instead of the whole suite.

## 9. Which tests run when

| Command | What it runs | When |
|---|---|---|
| `pytest -m smoke` | A few checks that the site is up and customers can log in | Every pull request, from step 2 |
| `pytest` | Everything | Before a merge |
| `pytest -m p1` | High-priority tests only | When time is short |
| `pytest -m api` | API tests, no browser | From step 3 |
| `pytest -m e2e` | Whole journeys | From step 6 |

Every test says where it runs (`ui`, `api` or `e2e`), how important it is (`p1`, `p2` or `p3`) and which written case it belongs to (`tc`).

## 10. CI/CD

| Stage | Trigger | What happens | Step |
|---|---|---|---|
| Commit check | Every commit | Ruff checks and formats the code | 1 |
| Code check | Every push and pull request to `dev` and `main` | Ruff runs again on a clean machine | 1 |
| Smoke tests | Every pull request | Start Toolshop in Docker, fill its database, wait until it answers, run the smoke tests. A red run blocks the merge | 2 |
| Nightly run | Every night, or by hand | The full suite on Chromium, Firefox and WebKit | 7 |
| Report | After the nightly run | Publish the Allure report on GitHub Pages, with test case IDs | 7 |

## 11. Flaky tests

A flaky test passes and fails without any change to the code. People stop believing red results, so it costs more than it gives.

1. **A pass on the second try is not a pass.** It's treated as flaky and looked into.
2. **Find the cause in the trace:** shared data, timing, the environment, or a real bug in the shop.
3. **Fix the cause.** Never add a sleep or a longer timeout just to turn a test green.
4. **If it can't be fixed the same day,** take it out of the pull request run and record it as an open problem.
5. **Automatic retries are the last resort,** for known environment problems in the nightly run only.

## 12. Security checks

These are ordinary checks any tester can run. Nothing here attacks the site.

| Check | Why it matters |
|---|---|
| Pages and API calls that need a login refuse visitors | Private data stays private |
| A customer can't open admin pages or call admin-only parts of the API, such as the user list and sales reports | Hiding a button isn't protection. The API must refuse too |
| A customer can't read another customer's invoice | One wrong number must not show someone else's data |
| Signing out ends the session | A shared computer is safe afterwards |
| Three wrong passwords lock the account, two don't | Slows down guessing without locking out people who mistype |
| SQL text in the login form is refused | Basic protection against injection |
| Passwords never appear in a web address | Addresses end up in logs and browser history |

The checks on account locking and on opening the account page without a login work today. The rest come in step 5.

## 13. From written case to merged test

1. **Write the case** in the [workbook](../test_cases/): what is checked, the steps, the data and the expected result. Give it the next free ID.
2. **Create a branch** from `dev`, such as `feature/cart-tests`.
3. **Automate it** with a page object or an API client.
4. **Break it on purpose once.** A test that can't fail proves nothing.
5. **Run it** alone, in the full run and in parallel, three times in a row.
6. **Update the workbook:** the status and the name of the test.
7. **Open a pull request into `dev`.** CI has to be green before it's merged.

## 14. Bug reports

Each confirmed bug gets its own file in `docs/bug_reports/` (step 8).

| Part | What goes in it |
|---|---|
| Title | What is wrong and where, in one line |
| Environment | Version of the site, browser and date |
| Steps | Numbered, starting from a clean browser |
| Expected and actual result | Next to each other, with the exact message |
| Evidence | Screenshot or trace, and the API answer if there is one |
| Severity | How much harm it does to a customer or the business |
| Priority | How soon it should be fixed |
| Found by | Test case ID and test name |

The bugs in the buggy version were put there on purpose, and Toolshop publishes a list of them. Reports from that version say so. A problem on the normal site is different: Toolshop's makers should hear about it.

## 15. Delivery steps

Each step is one feature branch and one pull request, and leaves the project working.

| Step | Branch | What gets added | Done when |
|---|---|---|---|
| **1. Framework and login** | `feature/login-test` | Settings, page objects, login tests, IDs, priority order, parallel runs, code checks in CI | Login tests pass in parallel and CI is green |
| **2. Toolshop inside CI** | `feature/ci-docker` | Toolshop in Docker, smoke tests on every pull request, evidence saved on failure | A test broken on purpose turns a pull request red and leaves a trace to download |
| **3. API tests** | `feature/api-tests` | API clients, response models, data builders, refused and invalid requests | API tests pass without a browser, and a wrong field type gives a readable error |
| **4. Shopping in the browser** | `feature/shopping-ui` | Page objects and tests for search, filters, product, cart and checkout | Every page has a normal case and at least one that should be refused |
| **5. Roles and permissions** | `feature/roles` | Login through the API, admin login, permission tests | A customer is refused admin pages, admin-only API calls and other customers' invoices |
| **6. End-to-end purchase** | `feature/e2e-checkout` | The full hybrid workflow from section 4 | It passes three times in a row, alone and in parallel |
| **7. Nightly run and report** | `feature/nightly-report` | Three browsers every night, public Allure report | Anyone can open the report from the README without signing in |
| **8. Bug hunt** | `docs/bug-reports` | A small set of tests for the buggy version, each bug written up | Every failure is explained by a bug report or a corrected test |

## 16. Risks and limits

| Risk | What I do about it |
|---|---|
| The public site changes, resets or goes down during a run | CI uses its own copy, and tests create what they need at the start |
| GitHub's servers can't open the public site | Same answer: a private copy in Docker |
| The account lock test locks a shared demo account until the next hourly reset | Only one test does it. In CI it will lock an account in the private copy instead |
| A test passes on Chromium only | Firefox and WebKit join in step 7 |
| The workbook and the code drift apart | The same IDs in both, compared before each merge |
| Too many browser tests make the suite slow | The browser only gets what needs a browser |

Toolshop is a practice app, so it has no real customers, payments or deadlines. The approach is what carries over to a real product.

## 17. When the project is finished

- [ ] Every P1 area in the risk table has tests at each level named there
- [ ] The end-to-end purchase passes in the browser and is confirmed through the API
- [ ] Every automated test has a written case, and every ID matches
- [ ] Smoke tests run on every pull request, and a red run blocks the merge
- [ ] The nightly run is green on three browsers, three nights in a row, or every failure has a bug report
- [ ] The report opens from the README without signing in
- [ ] Someone new can clone the project and run the smoke tests using only the README
