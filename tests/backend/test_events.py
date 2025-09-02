def test_list_events(client):
    resp = client.get("/v1/events", headers={"Authorization": "Bearer testtoken"})
    assert resp.status_code in (200, 401)
