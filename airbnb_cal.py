import os
import re
import requests
from datetime import date, timedelta, datetime
from icalendar import Calendar
from dotenv import load_dotenv

load_dotenv()

# Mapa de iCal URLs a Device IDs
PROPERTIES = [
    {
        "ical_url": os.getenv("AIRBNB_ICAL_1"),
        "device_id": os.getenv("TUYA_DEVICE_ID_1"),
        "name": "Propiedad 1",
    },
    {
        "ical_url": os.getenv("AIRBNB_ICAL_2"),
        "device_id": os.getenv("TUYA_DEVICE_ID_2"),
        "name": "Propiedad 2",
    },
    {
        "ical_url": os.getenv("AIRBNB_ICAL_3"),
        "device_id": os.getenv("TUYA_DEVICE_ID_3"),
        "name": "Propiedad 3",
    },
]


def extract_email(text):
    match = re.search(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", str(text))
    return match.group(0) if match else None


def get_reservations_starting_in(days=2):
    """
    Retorna reservas que inician en exactamente `days` días.
    Útil también con days=0 para pruebas inmediatas.
    """
    target_date = date.today() + timedelta(days=days)
    reservations = []

    for prop in PROPERTIES:
        if not prop["ical_url"] or not prop["device_id"]:
            continue

        try:
            response = requests.get(prop["ical_url"], timeout=10)
            cal = Calendar.from_ical(response.text)

            for component in cal.walk():
                if component.name != "VEVENT":
                    continue

                dtstart = component.get("DTSTART").dt
                dtend = component.get("DTEND").dt

                if hasattr(dtstart, "date"):
                    dtstart = dtstart.date()
                if hasattr(dtend, "date"):
                    dtend = dtend.date()

                if dtstart == target_date:
                    summary = str(component.get("SUMMARY", "Huésped"))
                    description = str(component.get("DESCRIPTION", ""))
                    email = extract_email(description)

                    reservations.append({
                        "guest_name": summary,
                        "email": email,
                        "checkin": dtstart,
                        "checkout": dtend,
                        "device_id": prop["device_id"],
                        "property_name": prop["name"],
                    })

        except Exception as e:
            print(f"⚠️  Error leyendo iCal de {prop['name']}: {e}")

    return reservations


def get_all_upcoming_reservations(days_ahead=30):
    """Lista todas las reservas próximas (útil para debug)."""
    today = date.today()
    reservations = []

    for prop in PROPERTIES:
        if not prop["ical_url"] or not prop["device_id"]:
            continue

        try:
            response = requests.get(prop["ical_url"], timeout=10)
            cal = Calendar.from_ical(response.text)

            for component in cal.walk():
                if component.name != "VEVENT":
                    continue

                dtstart = component.get("DTSTART").dt
                dtend = component.get("DTEND").dt

                if hasattr(dtstart, "date"):
                    dtstart = dtstart.date()
                if hasattr(dtend, "date"):
                    dtend = dtend.date()

                if today <= dtstart <= today + timedelta(days=days_ahead):
                    summary = str(component.get("SUMMARY", "Huésped"))
                    reservations.append({
                        "guest_name": summary,
                        "checkin": dtstart,
                        "checkout": dtend,
                        "property_name": prop["name"],
                        "days_until": (dtstart - today).days,
                    })

        except Exception as e:
            print(f"⚠️  Error: {e}")

    return sorted(reservations, key=lambda x: x["checkin"])
