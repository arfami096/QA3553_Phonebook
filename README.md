# Hybrid UI & API Test Automation Framework (Phonebook App)

[![UI Tests CI](https://github.com/arfami096/QA3553_Phonebook/actions/workflows/ci.yml/badge.svg)](https://github.com/arfami096/QA3553_Phonebook/actions/workflows/ci.yml)

End-to-end **UI and REST API test automation framework** for the **Phonebook** web application (`telranedu.web.app`). Built with **Python** and **Pytest**, containerized with **Docker**, and integrated into a cross-browser **GitHub Actions CI/CD** pipeline with automated **Allure** reporting on **GitHub Pages** and **Telegram** notifications.

## Tech Stack
* **Language:** Python 3.10+
* **Test Runner:** Pytest (`pytest-xdist`, custom hooks, session/function fixtures, `xfail(strict=True)`)
* **UI Automation:** Selenium WebDriver, Page Object Model (POM), `localStorage` token injection
* **API Automation:** Requests, stateless API client (`ContactApi`), raw payload tests, Swagger contract checks
* **Data & Models:** `@dataclass` models, `Faker`, `uuid4`
* **Containers & CI/CD:** Docker, Docker Compose, GitHub Actions matrix (Chrome & Firefox)
* **Reporting & Alerts:** Allure Report on GitHub Pages + Telegram Bot notifications

## Key Engineering Highlights
* **Hybrid UI + API Suite:** Covers auth, contact CRUD lifecycle, boundary values, negative validation, and token/authorization security checks.
* **Clean Test State & Teardown:** Session-scoped user setup to avoid DB clutter, plus `yield` fixtures (`contacts_to_cleanup`, `api_created_contact`) for guaranteed cleanup even on failure.
* **Defect & Contract Tracking:** Uses `@pytest.mark.xfail(..., strict=True)` to track known API discrepancies against Swagger and detect fixes (`XPASS`).
* **Cross-Browser Docker CI/CD:** Builds Docker image with Chrome & Firefox, runs parallel matrix jobs, publishes browser Allure reports to GitHub Pages, and sends Telegram summaries.

## Run Tests
```bash
pip install -r requirements.txt
pytest --browser chrome --headless -v
pytest -m api -v
docker-compose up --build
```

## Live Allure Reports
https://arfami096.github.io/QA3553_Phonebook/
