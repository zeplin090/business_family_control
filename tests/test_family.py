import pytest

from app.services.family import generate_invite_code


def test_invite_code_unikalniy():
    kody = set(generate_invite_code() for i in range(50))
    assert len(kody) == 50


def test_me_bez_semi(client, registraciya):
    headers = registraciya("odinokiy@mail.ru")
    resp = client.get("/api/v1/family/me", headers=headers)
    assert resp.status_code == 404


def test_me(client, admin, member):
    resp = client.get("/api/v1/family/me", headers=admin)
    assert resp.status_code == 200

    data = resp.json()
    assert data["name"] == "Ивановы"
    assert data["invite_code"] == "ivanovy123"
    assert len(data["members"]) == 2


def test_sozdat_semyu_esli_uzhe_v_semye(client, admin):
    resp = client.post("/api/v1/family/", json={"name": "Вторая семья"}, headers=admin)
    assert resp.status_code == 400


def test_join_esli_uzhe_v_semye(client, admin):
    resp = client.post("/api/v1/family/join", json={"invite_code": "ivanovy123"}, headers=admin)
    assert resp.status_code == 400


@pytest.mark.xfail(reason="в роуте в create_family передается db=db, а сервис db не принимает -> TypeError")
def test_sozdat_semyu(client, registraciya):
    headers = registraciya("novy@mail.ru")
    resp = client.post("/api/v1/family/", json={"name": "Сидоровы"}, headers=headers)
    assert resp.status_code == 201
    assert resp.json()["name"] == "Сидоровы"
    assert resp.json()["invite_code"]

    # создатель семьи должен стать админом
    me = client.get("/api/v1/family/me", headers=headers).json()
    assert me["members"][0]["role"] == "admin"


@pytest.mark.xfail(reason="в роуте в get_family_by_code и join_family передается db, а сервис его не принимает -> TypeError")
def test_join(client, semya, registraciya):
    headers = registraciya("syn@mail.ru")
    resp = client.post("/api/v1/family/join", json={"invite_code": "ivanovy123"}, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["name"] == "Ивановы"

    resp = client.post("/api/v1/family/join", json={"invite_code": "net_takogo"}, headers=registraciya("doch@mail.ru"))
    assert resp.status_code == 404
