from fastapi.testclient import TestClient


def test_create_address(client: TestClient, sample_payload: dict) -> None:
    response = client.post("/addresses", json=sample_payload)
    assert response.status_code == 201

    body = response.json()
    assert body["id"] is not None
    assert body["name"] == "HQ"
    assert body["latitude"] == 37.7749
    assert "created_at" in body and "updated_at" in body


def test_create_rejects_out_of_range_latitude(client: TestClient, sample_payload: dict) -> None:
    payload = {**sample_payload, "latitude": 999.0}
    response = client.post("/addresses", json=payload)
    assert response.status_code == 422


def test_create_rejects_blank_name(client: TestClient, sample_payload: dict) -> None:
    payload = {**sample_payload, "name": "   "}
    response = client.post("/addresses", json=payload)
    assert response.status_code == 422


def test_list_addresses(client: TestClient, sample_payload: dict) -> None:
    client.post("/addresses", json=sample_payload)
    client.post("/addresses", json={**sample_payload, "name": "Second"})

    response = client.get("/addresses")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_address(client: TestClient, sample_payload: dict) -> None:
    created = client.post("/addresses", json=sample_payload).json()
    response = client.get(f"/addresses/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_get_missing_address_returns_404(client: TestClient) -> None:
    response = client.get("/addresses/9999")
    assert response.status_code == 404


def test_update_address(client: TestClient, sample_payload: dict) -> None:
    created = client.post("/addresses", json=sample_payload).json()
    response = client.patch(f"/addresses/{created['id']}", json={"city": "Oakland"})
    assert response.status_code == 200

    body = response.json()
    assert body["city"] == "Oakland"
    assert body["street"] == sample_payload["street"]
    assert body["updated_at"] >= body["created_at"]


def test_update_missing_address_returns_404(client: TestClient) -> None:
    response = client.patch("/addresses/9999", json={"city": "X"})
    assert response.status_code == 404


def test_delete_address(client: TestClient, sample_payload: dict) -> None:
    created = client.post("/addresses", json=sample_payload).json()
    delete = client.delete(f"/addresses/{created['id']}")
    assert delete.status_code == 204

    assert client.get(f"/addresses/{created['id']}").status_code == 404


def test_delete_missing_address_returns_404(client: TestClient) -> None:
    response = client.delete("/addresses/9999")
    assert response.status_code == 404


def test_nearby_filters_by_distance(client: TestClient) -> None:
    sf = {"name": "SF", "street": "s", "city": "SF", "country": "USA",
          "latitude": 37.7749, "longitude": -122.4194}
    oakland = {**sf, "name": "Oakland", "latitude": 37.8044, "longitude": -122.2712}
    nyc = {**sf, "name": "NYC", "latitude": 40.7128, "longitude": -74.0060}
    for payload in (sf, oakland, nyc):
        client.post("/addresses", json=payload)

    response = client.get(
        "/addresses/nearby",
        params={"latitude": 37.7749, "longitude": -122.4194, "distance_km": 50},
    )
    assert response.status_code == 200
    names = {a["name"] for a in response.json()}
    assert names == {"SF", "Oakland"}


def test_nearby_requires_positive_distance(client: TestClient) -> None:
    response = client.get(
        "/addresses/nearby",
        params={"latitude": 0, "longitude": 0, "distance_km": 0},
    )
    assert response.status_code == 422
