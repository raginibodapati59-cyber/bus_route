# Source Code Snippets

All source code for the Bus Route Management System in one file. Each section shows the file's path in the repository.

## duration.py

```python
from datetime import datetime, timedelta


def route_duration(departure: datetime, arrival: datetime) -> timedelta:
    """Planned trip duration. Adds 24 hours when arrival is earlier than
    departure, so trips that cross midnight are handled correctly."""
    if arrival < departure:
        arrival += timedelta(hours=24)
    return arrival - departure
```

## app.py

```python
import os
import secrets
from datetime import datetime
from functools import wraps

import click
from flask import Flask, jsonify, request, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

from duration import route_duration

app = Flask(__name__)
# Set BRMS_SECRET_KEY in production so sessions survive restarts.
# Without it, a random key is generated each time the app starts.
app.config["SECRET_KEY"] = os.environ.get("BRMS_SECRET_KEY") or secrets.token_hex(32)
# MySQL in production, e.g. mysql+pymysql://user:password@host/brms
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("BRMS_DATABASE_URI", "sqlite:///brms.db")
db = SQLAlchemy(app)

ROLES = ("administrator", "coordinator", "driver", "passenger")


class User(db.Model):
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)


class Route(db.Model):
    route_id = db.Column(db.Integer, primary_key=True)
    route_name = db.Column(db.String(50), nullable=False)
    start_stop = db.Column(db.String(80), nullable=False)
    end_stop = db.Column(db.String(80), nullable=False)


class Bus(db.Model):
    bus_id = db.Column(db.Integer, primary_key=True)
    bus_number = db.Column(db.String(20), unique=True, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default="Active")


class Driver(db.Model):
    driver_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    phone = db.Column(db.String(15))
    status = db.Column(db.String(20), default="Available")


class Schedule(db.Model):
    schedule_id = db.Column(db.Integer, primary_key=True)
    route_id = db.Column(db.Integer, db.ForeignKey("route.route_id"), nullable=False)
    bus_id = db.Column(db.Integer, db.ForeignKey("bus.bus_id"), nullable=False)
    driver_id = db.Column(db.Integer, db.ForeignKey("driver.driver_id"), nullable=False)
    departure_time = db.Column(db.DateTime, nullable=False)
    arrival_time = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default="Scheduled")


# Create tables on startup, for both `python app.py` and `flask --app app ...`.
with app.app_context():
    db.create_all()


def require_role(*roles):
    """Role-based access control (FR-01, section 4.4)."""
    def wrap(view):
        @wraps(view)
        def inner(*args, **kwargs):
            if session.get("role") not in roles:
                return jsonify(error="Access denied"), 403
            return view(*args, **kwargs)
        return inner
    return wrap


@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    user = User.query.filter_by(username=data.get("username", "")).first()
    if not user or not check_password_hash(user.password_hash, data.get("password", "")):
        return jsonify(error="Invalid username or password"), 401
    session["user_id"], session["role"] = user.user_id, user.role
    return jsonify(message="Login successful", role=user.role)


@app.get("/api/routes")
def list_routes():
    routes = Route.query.order_by(Route.route_id).all()
    return jsonify([{"route_id": r.route_id, "route_name": r.route_name,
                     "start_stop": r.start_stop, "end_stop": r.end_stop} for r in routes])


@app.post("/api/schedules")
@require_role("coordinator", "administrator")
def create_schedule():
    data = request.get_json(silent=True) or {}
    required = ["route_id", "bus_id", "driver_id", "departure_time", "arrival_time"]
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify(error=f"Missing fields: {', '.join(missing)}"), 400

    dep = datetime.fromisoformat(data["departure_time"])
    duration = route_duration(dep, datetime.fromisoformat(data["arrival_time"]))
    if duration.total_seconds() == 0:
        return jsonify(error="Arrival must differ from departure"), 400
    arr = dep + duration  # store a consistent arrival, even across midnight

    # A bus or driver cannot be double-booked in an overlapping time window.
    for field in ("bus_id", "driver_id"):
        clash = Schedule.query.filter(
            getattr(Schedule, field) == data[field],
            Schedule.departure_time < arr,
            Schedule.arrival_time > dep,
        ).first()
        if clash:
            return jsonify(error=f"{field.replace('_id', '')} already assigned in this window"), 409

    sched = Schedule(route_id=data["route_id"], bus_id=data["bus_id"],
                     driver_id=data["driver_id"], departure_time=dep, arrival_time=arr)
    db.session.add(sched)
    db.session.commit()
    return jsonify(schedule_id=sched.schedule_id,
                   duration_minutes=int(duration.total_seconds() // 60)), 201


@app.cli.command("create-user")
@click.option("--username", prompt=True)
@click.option("--role", type=click.Choice(ROLES), prompt=True)
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
def create_user(username, role, password):
    """Create a user. The password is stored only as a salted hash."""
    if User.query.filter_by(username=username).first():
        raise click.ClickException(f"User '{username}' already exists.")
    db.session.add(User(username=username, role=role,
                        password_hash=generate_password_hash(password)))
    db.session.commit()
    click.echo(f"Created {role} user '{username}'.")


if __name__ == "__main__":
    app.run(debug=True)
```

## tests/test_duration.py

```python
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from duration import route_duration  # noqa: E402


def test_tc07_duration_0800_to_0915_is_75_minutes():
    dep = datetime(2026, 12, 15, 8, 0)
    arr = datetime(2026, 12, 15, 9, 15)
    assert route_duration(dep, arr) == timedelta(minutes=75)


def test_trip_crossing_midnight():
    dep = datetime(2026, 12, 15, 23, 30)
    arr = datetime(2026, 12, 15, 0, 15)
    assert route_duration(dep, arr) == timedelta(minutes=45)
```

## requirements.txt

```text
Flask>=3.0
Flask-SQLAlchemy>=3.1
pytest>=8.0
```

