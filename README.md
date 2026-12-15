# Bus Route Management System

Software Engineering PBL project, II B.Tech I Semester, CSE (AI & ML), VVIT University (2026-27).

A web-based system that replaces register and spreadsheet-based bus management with one central database for routes, stops, buses, drivers and schedules. Coordinators publish schedules, drivers see their trips, and passengers look up routes and timings.

**Team:** B. Ragini (2025DAMBT10250), B. Mounikanjali (2025DAMBT10253), Ch. Hema Latha (2025DAMBT10319), Ch. Maha Sri Varna (2025DAMBT10320)
**Course instructor:** Dr T. Kameswara Rao

## Repository contents

| Folder | Contents |
|---|---|
| `docs/` | Project report (Communication, Planning, Modeling, Construction, Testing, Deployment, Conclusion) |
| `presentation/` | Project presentation (`BRMS_Presentation.pptx`) |
| `source_code/` | Flask snippets: models, login, routes, validated scheduling, route duration logic |
| `source_code/tests/` | Unit tests for route duration (TC07 and midnight crossing) |
| `api/` | API documentation for the implemented endpoints |

## Running the code snippets

```bash
cd source_code
pip install -r requirements.txt
pytest tests/          # route duration tests
python app.py          # starts the API on http://127.0.0.1:5000
```

The default database is SQLite for local testing. The report specifies MySQL for production; change `SQLALCHEMY_DATABASE_URI` in `app.py` to switch.

## Technology

HTML, CSS, JavaScript and Bootstrap (frontend) · Python Flask (backend; Django is the alternative noted in the report) · MySQL (database) · Selenium and Postman (testing) · Git and GitHub (version control)

## Scope

Included in the initial version: bus, driver, route and stop management; schedules and bus-driver assignment; login, roles and reports.
Not included: live GPS tracking, traffic-based optimization, online ticket payment, vehicle maintenance prediction.
