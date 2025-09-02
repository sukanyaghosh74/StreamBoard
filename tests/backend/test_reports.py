def test_kpis(client):
    resp = client.get("/v1/reports/kpis", headers={"Authorization": "Bearer testtoken"})
    assert resp.status_code in (200, 401)
