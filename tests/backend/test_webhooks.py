def test_webhook_ingest(client):
    resp = client.post(
        "/v1/webhooks/event",
        headers={"X-API-KEY": "changeme"},
        json={"id": "evt-1", "ts": 1690000000, "type": "payment", "data": {}},
    )
    assert resp.status_code == 202
    assert "event_id" in resp.json()
