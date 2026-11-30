from helpers import free_seat, new_customer


def test_confirm_sends_notification():
    client = new_customer()
    session_id, seat = free_seat(client)
    booking = client.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]}).json()
    client.post(f"/bookings/{booking['id']}/confirm")

    items = client.get("/me/notifications", params={"booking_id": booking["id"]}).json()
    assert len(items) == 1
