# Bus Route Management System: API Documentation

Base URL (local development): `http://127.0.0.1:5000`
Format: JSON. Authentication uses a server-side session cookie set by `/api/login`.

## Endpoints

| Method | Endpoint | Role | Purpose | Success | Errors |
|---|---|---|---|---|---|
| POST | `/api/login` | Public | Authenticate a user (FR-01) | 200 | 401 invalid credentials |
| GET | `/api/routes` | Public | List routes for passengers (FR-07, TC04) | 200 | none |
| POST | `/api/schedules` | Coordinator, Administrator | Create a validated schedule (FR-05, FR-06, TC05) | 201 | 400 missing fields or zero duration; 403 access denied; 409 bus or driver clash |

## POST /api/login

Users are created first with `flask --app app create-user` (run from `source_code/`).

Request:
```json
{ "username": "coord01", "password": "example-password" }
```
Response (200):
```json
{ "message": "Login successful", "role": "coordinator" }
```

## GET /api/routes

Response (200):
```json
[
  { "route_id": 1, "route_name": "R101", "start_stop": "Central Bus Station", "end_stop": "University Campus" }
]
```

## POST /api/schedules

Request (times are ISO 8601; arrival may be earlier than departure for midnight trips):
```json
{
  "route_id": 1,
  "bus_id": 12,
  "driver_id": 3,
  "departure_time": "2026-12-15T08:00:00",
  "arrival_time": "2026-12-15T09:15:00"
}
```
Response (201):
```json
{ "schedule_id": 7, "duration_minutes": 75 }
```
Error (409):
```json
{ "error": "bus already assigned in this window" }
```

## Error format

All errors return `{ "error": "<message>" }` with the matching HTTP status code.
