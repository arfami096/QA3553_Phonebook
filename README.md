# Hybrid UI & API Test Automation Framework (Phonebook App)

[![UI Tests CI](https://github.com/arfami096/QA3553_Phonebook/actions/workflows/ci.yml/badge.svg)](https://github.com/arfami096/QA3553_Phonebook/actions/workflows/ci.yml)

End-to-end **UI and REST API test automation framework** for the **Phonebook** web application (`telranedu.web.app`). Built with **Python** and **Pytest**, containerized with **Docker**, and integrated into a cross-browser **GitHub Actions CI/CD** pipeline with **Allure** reporting on **GitHub Pages** and **Telegram** notifications.

## Tech Stack
- **Language:** Python 3.10+
- **Test Runner:** Pytest (`pytest-xdist`, custom hooks, session/function fixtures, `xfail(strict=True)`)
- **UI Automation:** Selenium WebDriver, Page Object Model (POM), `localStorage` token injection (`StorageHelper`)
- **API Automation:** Requests, API clients (`ContactApi`, `ApiClient`), raw payload & security checks
- **Data & Models:** `@dataclass` models (`Contact`, `User`), `Faker`, `uuid4`
- **Containers & CI/CD:** Docker, Docker Compose, GitHub Actions matrix (`chrome`, `firefox`)
- **Reporting & Alerts:** Allure Report on GitHub Pages + Telegram Bot notifications

## Project Structure
```text
pages/            # Page Objects: BasePage, LoginPage, RegistrationPage, AddPage, ContactsPage
tests/
  UI/             # Selenium UI tests (auth, registration, CRUD & validation on contacts)
  API/            # REST API, lifecycle, security & contract tests + API conftest
  conftest.py     # WebDriver factory (--browser, --headless), auth/page fixtures, failure hooks
models/           # Dataclasses: Contact, User
utils/            # API clients, test data generators, assertions, storage/screenshot helpers, logger
.github/workflows/
  ci.yml          # Docker build, Chrome/Firefox matrix, Allure report on GH Pages, Telegram alert
config.py         # Environment config (BASE_URL, API_URL, DEFAULT_TIMEOUT, credentials)
pytest.ini        # Pytest settings and markers
Dockerfile        # Python 3.10-slim + Chrome + Firefox ESR + dependencies
docker-compose.yml
```

## Key Engineering Highlights
- **Hybrid UI + API Suite:** Covers auth, contact CRUD lifecycle, boundary values, negative validation, and API authorization/security checks.
- **Clean Test State & Teardown:** Session-scoped API user (`api_session_user`) plus `yield` fixtures (`contacts_to_cleanup`, `api_created_contact`) for cleanup even on test failure.
- **Defect & Contract Tracking:** Uses `@pytest.mark.xfail(..., strict=True)` to track known discrepancies against specs/Swagger and detect fixes (`XPASS`).
- **Cross-Browser Docker CI/CD:** Builds Docker image with Chrome & Firefox ESR, runs parallel matrix jobs, publishes browser Allure reports to GitHub Pages, and sends Telegram summaries.

## Run Tests
```bash
pip install -r requirements.txt
pytest --browser chrome --headless -v
pytest -m api -v
docker compose up --build
```

## Notes & Environment Constraints
- **Shared Test Environment:** Tests run against the external `telranedu.web.app` UI and `contactapp-telran-backend.herokuapp.com` API; shared environment state and network latency can affect timing.
- **Known App Behaviors:** Discrepancies between application behavior and expected specs/validation rules are isolated via `xfail` rather than masking failures with loose assertions.

## Live Allure Reports
https://arfami096.github.io/QA3553_Phonebook/
