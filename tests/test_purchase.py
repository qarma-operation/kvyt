from helpers import free_seat, new_customer, seat_state


def test_purchase_one_seat():
    client = new_customer()
    session_id, seat = free_seat(client)

    r = client.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]})
    assert r.status_code == 201
    booking = r.json()
    try:
        assert booking["status"] == "HELD"
        assert booking["total_uah"] == seat["price_uah"]

        r = client.post(f"/bookings/{booking['id']}/confirm")
        assert r.status_code == 200
        assert r.json()["status"] == "CONFIRMED"

        assert [my_booking["id"] for my_booking in client.get("/bookings").json()] == [booking["id"]]
        assert seat_state(client, session_id, seat["id"]) == "sold"
    finally:
        client.post(f"/bookings/{booking['id']}/cancel")


def test_same_seat_for_second_customer_is_409():
    anna, borys = new_customer(), new_customer()
    session_id, seat = free_seat(anna)
    first = anna.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]}).json()
    try:
        r = borys.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]})

        assert r.status_code == 409
        assert r.json()["error"]["code"] == "seat_already_held"
    finally:
        anna.post(f"/bookings/{first['id']}/cancel")


def test_confirm_twice_is_409():
    client = new_customer()
    session_id, seat = free_seat(client)
    booking = client.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]}).json()
    try:
        client.post(f"/bookings/{booking['id']}/confirm")

        r = client.post(f"/bookings/{booking['id']}/confirm")

        assert r.status_code == 409
        assert r.json()["error"]["code"] == "invalid_booking_status"
    finally:
        client.post(f"/bookings/{booking['id']}/cancel")
