# Sauce Demo — Login QA Automation

Three isolated, browser-based login regression tests using Python, Playwright and the standard library's `unittest` runner. The target is the public [Sauce Demo practice shop](https://www.saucedemo.com/). No live employer system, real account credentials, or private data is involved.

## What the tests cover

| ID | Case | Expected result |
|---|---|---|
| LOGIN-01 | `standard_user` + public demo password | Inventory opens and Products/sort controls are visible. |
| LOGIN-02 | `locked_out_user` + public demo password | Login stays blocked; exact message: `Epic sadface: Sorry, this user has been locked out.` |
| LOGIN-03 | `standard_user` + deliberately incorrect sample password | Login stays blocked; exact message: `Epic sadface: Username and password do not match any user in this service` |

The valid password is the public sample password displayed on the site's login page, not a personal password.

## How to run

Prerequisites: Python 3.10+ and an internet connection. From the repository root:

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### macOS / Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python -m unittest discover -s tests -v
```

On Linux, install the browser's OS dependencies if Playwright asks: `python -m playwright install --with-deps chromium` (use the virtual-environment Python; administrator access may be needed).

The default run is headless. To watch the browser, set `HEADED=1` before the test command; in PowerShell, `$env:HEADED = "1"`.

A successful suite prints three test names ending in `ok`, then `Ran 3 tests` and `OK`. A failed assertion or launch error causes a non-zero exit code. This is expected output, not a claimed execution log.

## Run in GitHub Actions

Open **Actions → Sauce Demo Login QA → Run workflow**, select `main`, and click **Run workflow**. This manually starts a single Ubuntu runner, installs the pinned Python package and Chromium, then runs all three tests. It does not schedule recurring runs.

## Design choices

- A fresh browser context is used per test, so prior sessions and the cart cannot affect results.
- Human-readable locators identify the username/password fields, Login button, and error alert.
- Playwright's retrying assertions wait for the UI rather than using fixed sleeps.
- Negative cases assert the expected visible error and confirm the page stays on login.
- The browser and each context are closed even on failure.

## Verification and AI disclosure

On 29 December 2026 (IST), the three login outcomes were independently checked in a live cloud Chrome session: valid credentials reached the product inventory, and both negative cases displayed exactly the messages listed above. The standalone test source was syntax-checked. The cloud workstation could not download Chromium (HTTP 403), so the same test suite was executed in GitHub Actions instead. **All three automated tests passed** on 29 December 2026: 3 tests in 2.607 seconds; workflow successful in 1m 13s. [Inspect the actual GitHub Actions run and logs](https://github.com/Devansh1Singh/sauce-demo-login-qa/actions/runs/52370440111/job/161984976163).

ChatGPT assisted with the test implementation, the live UI checks and README. The applicant should review and be ready to explain each assertion. No load or security testing is performed.
