from datetime import timedelta
from jose import jwt

from app.core.security import get_password_hash, verify_password, create_access_token, SECRET_KEY, ALGORITHM


def test_hash_ne_raven_parolu():
    '''хеш не должен совпадать с самим паролем'''
    h = get_password_hash("qwerty123")
    assert h != "qwerty123"


def test_verify_password():
    h = get_password_hash("qwerty123")
    assert verify_password("qwerty123", h)
    assert not verify_password("nepravilniy", h)


def test_raznye_hashi():
    '''у bcrypt соль, поэтому два хеша одного пароля разные'''
    assert get_password_hash("123456") != get_password_hash("123456")


def test_token_soderzhit_email():
    token = create_access_token({"sub": "test@mail.ru"})
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert payload["sub"] == "test@mail.ru"
    assert "exp" in payload


def test_protuhshiy_token(client, registraciya):
    '''токен с истекшим сроком не должен пускать'''
    registraciya("test@mail.ru")
    token = create_access_token({"sub": "test@mail.ru"}, expires_delta=timedelta(minutes=-1))
    resp = client.get("/api/v1/categories/", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 401
