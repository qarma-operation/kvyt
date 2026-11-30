import uuid

import httpx

BASE_URL = "http://localhost:8080/api/v1"


# --- підготовка даних через API ---------------------------------------------

def new_customer():
    """Новий користувач на кожен тест: ні з ким не ділить броні й налаштування."""
    email = f"test-{uuid.uuid4().hex[:8]}@example.com"
    password = "Passw0rd!"
    r = httpx.post(f"{BASE_URL}/auth/register",
                   json={"email": email, "password": password, "full_name": "Тест Покупець"})
    assert r.status_code == 201, r.text
    token = httpx.post(f"{BASE_URL}/auth/login",
                       json={"email": email, "password": password}).json()["access_token"]
    return httpx.Client(base_url=BASE_URL, headers={"Authorization": f"Bearer {token}"})


def free_seat(client):
    """Вільне місце просто зараз, а не «місце A1 з сиду»."""
    event_id = client.get("/events").json()["items"][0]["id"]
    session_id = client.get(f"/events/{event_id}/sessions").json()[0]["id"]
    seats = client.get(f"/sessions/{session_id}/seats").json()["seats"]
    return session_id, next(place for place in seats if place["state"] == "available")


def seat_state(client, session_id, seat_id):
    seats = client.get(f"/sessions/{session_id}/seats").json()["seats"]
    return next(place for place in seats if place["id"] == seat_id)["state"]


# --- тести ------------------------------------------------------------------

def test_hold_then_cancel_frees_the_seat():
    client = new_customer()
    session_id, seat = free_seat(client)
    booking = client.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]}).json()

    r = client.post(f"/bookings/{booking['id']}/cancel")

    assert r.status_code == 200
    assert r.json()["status"] == "CANCELLED"
    assert seat_state(client, session_id, seat["id"]) == "available"
