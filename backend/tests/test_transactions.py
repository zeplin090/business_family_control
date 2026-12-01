from decimal import Decimal


def sozdat(client, headers, category_id, amount=500, data="2024-05-10", comment="хлеб"):
    return client.post("/api/v1/transactions/", json={
        "amount": amount,
        "date": data,
        "comment": comment,
        "category_id": category_id
    }, headers=headers)


def test_sozdat_tranzakciyu(client, admin, kategoriya):
    resp = sozdat(client, admin, kategoriya["id"])
    assert resp.status_code == 201

    data = resp.json()["transaction"]
    assert Decimal(data["amount"]) == Decimal("500")
    assert data["date"] == "2024-05-10"
    assert data["comment"] == "хлеб"
    assert data["category_id"] == kategoriya["id"]
    assert data["user_id"] is not None


def test_bez_kommentariya(client, admin, kategoriya):
    resp = client.post("/api/v1/transactions/", json={
        "amount": 100,
        "date": "2024-05-10",
        "category_id": kategoriya["id"]
    }, headers=admin)
    assert resp.status_code == 201
    assert resp.json()["transaction"]["comment"] is None


def test_nulevaya_summa(client, admin, kategoriya):
    resp = sozdat(client, admin, kategoriya["id"], amount=0)
    assert resp.status_code == 422


def test_otricatelnaya_summa(client, admin, kategoriya):
    resp = sozdat(client, admin, kategoriya["id"], amount=-100)
    assert resp.status_code == 422


def test_bez_semi(client, registraciya):
    headers = registraciya("odinokiy@mail.ru")
    resp = sozdat(client, headers, 1)
    assert resp.status_code == 400


def test_spisok(client, admin, member, kategoriya):
    sozdat(client, admin, kategoriya["id"], amount=100)
    sozdat(client, member, kategoriya["id"], amount=200)
    sozdat(client, member, kategoriya["id"], amount=300)

    resp = client.get("/api/v1/transactions/", headers=admin)
    assert resp.status_code == 200
    assert len(resp.json()) == 3


def test_spisok_skip_limit(client, admin, kategoriya):
    for i in range(5):
        sozdat(client, admin, kategoriya["id"], amount=100 + i)

    resp = client.get("/api/v1/transactions/?skip=1&limit=2", headers=admin)
    assert len(resp.json()) == 2


def test_spisok_bez_semi(client, registraciya):
    headers = registraciya("odinokiy@mail.ru")
    resp = client.get("/api/v1/transactions/", headers=headers)
    assert resp.json() == []


def test_poluchit_po_id(client, admin, kategoriya):
    tid = sozdat(client, admin, kategoriya["id"]).json()["transaction"]["id"]

    resp = client.get(f"/api/v1/transactions/{tid}", headers=admin)
    assert resp.status_code == 200
    assert resp.json()["id"] == tid


def test_net_takoy(client, admin):
    resp = client.get("/api/v1/transactions/9999", headers=admin)
    assert resp.status_code == 404


def test_chuzhuyu_ne_vidno(client, admin, kategoriya, chuzhoy):
    '''юзер из другой семьи не должен ни видеть ни менять ни удалять наши траты'''
    tid = sozdat(client, admin, kategoriya["id"]).json()["transaction"]["id"]

    assert client.get(f"/api/v1/transactions/{tid}", headers=chuzhoy).status_code == 404
    assert client.patch(f"/api/v1/transactions/{tid}", json={"amount": 1}, headers=chuzhoy).status_code == 404
    assert client.delete(f"/api/v1/transactions/{tid}", headers=chuzhoy).status_code == 404
    assert client.get("/api/v1/transactions/", headers=chuzhoy).json() == []


def test_izmenit(client, admin, kategoriya):
    tid = sozdat(client, admin, kategoriya["id"]).json()["transaction"]["id"]

    resp = client.patch(f"/api/v1/transactions/{tid}", json={"amount": 750, "comment": "молоко"}, headers=admin)
    assert resp.status_code == 200
    assert Decimal(resp.json()["transaction"]["amount"]) == Decimal("750")
    assert resp.json()["transaction"]["comment"] == "молоко"
    assert resp.json()["transaction"]["date"] == "2024-05-10"


def test_izmenit_na_nol(client, admin, kategoriya):
    tid = sozdat(client, admin, kategoriya["id"]).json()["transaction"]["id"]
    resp = client.patch(f"/api/v1/transactions/{tid}", json={"amount": 0}, headers=admin)
    assert resp.status_code == 422


def test_udalit(client, admin, kategoriya):
    tid = sozdat(client, admin, kategoriya["id"]).json()["transaction"]["id"]

    resp = client.delete(f"/api/v1/transactions/{tid}", headers=admin)
    assert resp.status_code == 204

    resp = client.get(f"/api/v1/transactions/{tid}", headers=admin)
    assert resp.status_code == 404

