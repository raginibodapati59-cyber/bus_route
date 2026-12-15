from datetime import datetime, timedelta


def route_duration(departure: datetime, arrival: datetime) -> timedelta:
    """Planned trip duration. Adds 24 hours when arrival is earlier than
    departure, so trips that cross midnight are handled correctly."""
    if arrival < departure:
        arrival += timedelta(hours=24)
    return arrival - departure
