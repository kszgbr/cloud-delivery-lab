SLOT = "2027-03-01T09:00:00+01:00"


def make_patient(client) -> str:
    response = client.post(
        "/patients", json={"full_name": "Test Patient", "date_of_birth": "1990-01-01"}
    )
    return response.json()["id"]


def book(client, patient_id, clinic_id="budapest-1", starts_at=SLOT):
    return client.post(
        "/appointments",
        json={"patient_id": patient_id, "clinic_id": clinic_id, "starts_at": starts_at},
    )


def test_booking_returns_201_with_status_booked(client):
    patient_id = make_patient(client)

    response = book(client, patient_id)

    assert response.status_code == 201
    body = response.json()
    assert body["patient_id"] == patient_id
    assert body["clinic_id"] == "budapest-1"
    assert body["status"] == "booked"


def test_booking_for_unknown_patient_returns_404(client):
    response = book(client, "00000000-0000-0000-0000-000000000000")

    assert response.status_code == 404


def test_booking_rejects_start_time_without_timezone(client):
    patient_id = make_patient(client)

    response = book(client, patient_id, starts_at="2027-03-01T09:00:00")

    assert response.status_code == 422


def test_double_booking_the_same_clinic_slot_returns_409(client):
    book(client, make_patient(client))

    response = book(client, make_patient(client))

    assert response.status_code == 409


def test_same_slot_at_a_different_clinic_is_allowed(client):
    book(client, make_patient(client), clinic_id="budapest-1")

    response = book(client, make_patient(client), clinic_id="debrecen-1")

    assert response.status_code == 201


def test_cancel_sets_status_cancelled(client):
    appointment = book(client, make_patient(client)).json()

    response = client.post(f"/appointments/{appointment['id']}/cancel")

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


def test_cancelled_slot_can_be_booked_again(client):
    appointment = book(client, make_patient(client)).json()
    client.post(f"/appointments/{appointment['id']}/cancel")

    response = book(client, make_patient(client))

    assert response.status_code == 201


def test_cancelling_twice_returns_409(client):
    appointment = book(client, make_patient(client)).json()
    client.post(f"/appointments/{appointment['id']}/cancel")

    response = client.post(f"/appointments/{appointment['id']}/cancel")

    assert response.status_code == 409


def test_list_returns_a_patients_appointments_ordered_by_start(client):
    patient_id = make_patient(client)
    book(client, patient_id, starts_at="2027-03-02T10:00:00+01:00")
    book(client, patient_id, starts_at="2027-03-01T10:00:00+01:00")
    book(client, make_patient(client), starts_at="2027-03-01T11:00:00+01:00")

    response = client.get("/appointments", params={"patient_id": patient_id})

    assert response.status_code == 200
    starts = [a["starts_at"] for a in response.json()]
    assert len(starts) == 2
    assert starts == sorted(starts)
