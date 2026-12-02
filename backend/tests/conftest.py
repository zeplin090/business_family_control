import os
import tempfile

# чтобы тесты не лезли в постгрес из докера подсовываем sqlite
# делать это надо ДО импорта app, там engine создается сразу при импорте
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.gettempdir(), "family_budget_test.db")

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.db.session import Base, engine, SessionLocal
from app.models.user import User, RoleEnum
from app.models.family import Family


@pytest.fixture(autouse=True)
def chistaya_baza():
    '''перед каждым тестом пересоздаем таблицы, чтобы тесты друг другу не мешали'''
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def db():
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def registraciya(client):
    '''регает юзера, логинится и возвращает заголовки с токеном'''

    def _reg(email, password="qwerty123", full_name="Тестовый"):
        client.post("/api/v1/auth/register", json={
            "email": email,
            "password": password,
            "full_name": full_name
        })
        resp = client.post("/api/v1/auth/login", data={"username": email, "password": password})
        token = resp.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _reg


def dobavit_v_semyu(db, email, family_id, role):
    user = db.query(User).filter(User.email == email).first()
    user.family_id = family_id
    user.role = role
    db.commit()
    return user


@pytest.fixture
def semya(db):
    family = Family(name="Ивановы", invite_code="ivanovy123")
    db.add(family)
    db.commit()
    db.refresh(family)
    return family


@pytest.fixture
def admin(db, semya, registraciya):
    headers = registraciya("papa@mail.ru", full_name="Папа")
    dobavit_v_semyu(db, "papa@mail.ru", semya.id, RoleEnum.ADMIN)
    return headers


@pytest.fixture
def member(db, semya, registraciya):
    headers = registraciya("mama@mail.ru", full_name="Мама")
    dobavit_v_semyu(db, "mama@mail.ru", semya.id, RoleEnum.MEMBER)
    return headers


@pytest.fixture
def chuzhoy(db, registraciya):
    '''юзер из другой семьи, нужен чтоб проверить что чужое не видно'''
    family = Family(name="Петровы", invite_code="petrovy456")
    db.add(family)
    db.commit()
    headers = registraciya("petrov@mail.ru", full_name="Петров")
    dobavit_v_semyu(db, "petrov@mail.ru", family.id, RoleEnum.ADMIN)
    return headers


@pytest.fixture
def kategoriya(client, admin):
    '''категория расходов с лимитом 1000'''
    resp = client.post("/api/v1/categories/", json={
        "name": "Продукты",
        "type": "expense",
        "monthly_limit": 1000
    }, headers=admin)
    return resp.json()
