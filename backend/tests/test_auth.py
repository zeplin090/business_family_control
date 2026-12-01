def test_registraciya(client):
    resp = client.post("/api/v1/auth/register", json={
        "email": "ivan@mail.ru",
        "password": "qwerty123",
        "full_name": "Иван"
    })
    assert resp.status_code == 201

    data = resp.json()
    assert data["email"] == "ivan@mail.ru"
    assert data["full_name"] == "Иван"
    assert data["family_id"] is None
    # пароль наружу отдаваться не должен
    assert "password" not in data
    assert "hashed_password" not in data


def test_registraciya_dva_raza(client):
    user = {"email": "ivan@mail.ru", "password": "qwerty123", "full_name": "Иван"}
    client.post("/api/v1/auth/register", json=user)
    resp = client.post("/api/v1/auth/register", json=user)
    assert resp.status_code == 400


def test_korotkiy_parol(client):
    resp = client.post("/api/v1/auth/register", json={
        "email": "ivan@mail.ru",
        "password": "123",
        "full_name": "Иван"
    })
    assert resp.status_code == 422


def test_kriviy_email(client):
    resp = client.post("/api/v1/auth/register", json={
        "email": "eto ne email",
        "password": "qwerty123",
        "full_name": "Иван"
    })
    assert resp.status_code == 422


def test_login(client):
    client.post("/api/v1/auth/register", json={"email": "ivan@mail.ru", "password": "qwerty123", "full_name": "Иван"})

    resp = client.post("/api/v1/auth/login", data={"username": "ivan@mail.ru", "password": "qwerty123"})
    assert resp.status_code == 200
    assert resp.json()["token_type"] == "bearer"
    assert resp.json()["access_token"]


def test_login_ne_tot_parol(client):
    client.post("/api/v1/auth/register", json={"email": "ivan@mail.ru", "password": "qwerty123", "full_name": "Иван"})

    resp = client.post("/api/v1/auth/login", data={"username": "ivan@mail.ru", "password": "ne_tot"})
    assert resp.status_code == 401


def test_login_net_takogo_usera(client):
    resp = client.post("/api/v1/auth/login", data={"username": "nikto@mail.ru", "password": "qwerty123"})
    assert resp.status_code == 401


def test_bez_tokena(client):
    resp = client.get("/api/v1/categories/")
    assert resp.status_code == 401


def test_musorniy_token(client):
    resp = client.get("/api/v1/categories/", headers={"Authorization": "Bearer abrakadabra"})
    assert resp.status_code == 401
