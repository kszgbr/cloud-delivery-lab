def create_patient(client, **overrides):
    payload = {"full_name": "Test Patient", "date_of_birth": "1985-04-12"} | overrides
    return client.post("/patients", json=payload)


def test_create_patient_returns_201_and_the_record(client):
    response = create_patient(client, full_name="Anna Synthetic")

    assert response.status_code == 201
    body = response.json()
    assert body["full_name"] == "Anna Synthetic"
    assert body["date_of_birth"] == "1985-04-12"
    assert body["id"]


def test_get_patient_returns_the_created_record(client):
    created = create_patient(client).json()

    response = client.get(f"/patients/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_unknown_patient_returns_404(client):
    response = client.get("/patients/00000000-0000-0000-0000-000000000000")

    assert response.status_code == 404
