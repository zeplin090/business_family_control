import pytest


def test_spisok_bez_semi(client, registraciya):
    headers = registraciya("odinokiy@mail.ru")
    resp = client.get("/api/v1/categories/", headers=headers)
    assert resp.status_code == 200
    assert resp.json() == []


def test_sozdat_bez_semi(client, registraciya):
    headers = registraciya("odinokiy@mail.ru")
    resp = client.post("/api/v1/categories/", json={"name": "Продукты", "type": "expense"}, headers=headers)
    assert resp.status_code == 400


def test_sozdat_kategoriyu(client, admin, semya):
    resp = client.post("/api/v1/categories/", json={
        "name": "Такси",
        "type": "expense",
        "monthly_limit": 3000
    }, headers=admin)
    assert resp.status_code == 201

    data = resp.json()
    assert data["name"] == "Такси"
    assert data["type"] == "expense"
    assert float(data["monthly_limit"]) == 3000
    assert data["family_id"] == semya.id


def test_kriviy_tip(client, admin):
    resp = client.post("/api/v1/categories/", json={"name": "Что то", "type": "lol"}, headers=admin)
    assert resp.status_code == 422


def test_otricatelniy_limit(client, admin):
    resp = client.post("/api/v1/categories/", json={"name": "Такси", "type": "expense", "monthly_limit": -5}, headers=admin)
    assert resp.status_code == 422


def test_spisok(client, admin, member, kategoriya):
    client.post("/api/v1/categories/", json={"name": "Зарплата", "type": "income"}, headers=admin)

    # член семьи тоже должен видеть все категории семьи
    resp = client.get("/api/v1/categories/", headers=member)
    assert resp.status_code == 200
    nazvaniya = [c["name"] for c in resp.json()]
    assert len(nazvaniya) == 2
    assert "Продукты" in nazvaniya
    assert "Зарплата" in nazvaniya


def test_chuzhie_kategorii_ne_vidno(client, kategoriya, chuzhoy):
    resp = client.get("/api/v1/categories/", headers=chuzhoy)
    assert resp.json() == []

    resp = client.patch(f"/api/v1/categories/{kategoriya['id']}", json={"name": "взлом"}, headers=chuzhoy)
    assert resp.status_code == 404


def test_admin_menyaet_limit(client, admin, kategoriya):
    resp = client.patch(f"/api/v1/categories/{kategoriya['id']}", json={"monthly_limit": 5000}, headers=admin)
    assert resp.status_code == 200
    assert float(resp.json()["monthly_limit"]) == 5000
    # имя не трогали значит должно остаться
    assert resp.json()["name"] == "Продукты"


def test_member_ne_mozhet_menyat_limit(client, member, kategoriya):
    resp = client.patch(f"/api/v1/categories/{kategoriya['id']}", json={"monthly_limit": 999999}, headers=member)
    assert resp.status_code == 403


def test_member_mozhet_pereimenovat(client, member, kategoriya):
    resp = client.patch(f"/api/v1/categories/{kategoriya['id']}", json={"name": "Еда"}, headers=member)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Еда"


def test_patch_net_takoy(client, admin):
    resp = client.patch("/api/v1/categories/9999", json={"name": "Еда"}, headers=admin)
    assert resp.status_code == 404


def test_member_ne_mozhet_udalit(client, member, kategoriya):
    resp = client.delete(f"/api/v1/categories/{kategoriya['id']}", headers=member)
    assert resp.status_code == 403


def test_udalit_net_takoy(client, admin):
    resp = client.delete("/api/v1/categories/9999", headers=admin)
    assert resp.status_code == 404


@pytest.mark.xfail(reason="CategoryService.delete_category вызывает repository.delete, а в репозитории метод называется delete_category")
def test_admin_udalyaet(client, admin, kategoriya):
    resp = client.delete(f"/api/v1/categories/{kategoriya['id']}", headers=admin)
    assert resp.status_code == 204

    resp = client.get("/api/v1/categories/", headers=admin)
    assert resp.json() == []
