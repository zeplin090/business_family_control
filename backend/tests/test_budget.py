from datetime import date
from decimal import Decimal

from app.models.category import Category, TransactionType
from app.models.transaction import Transaction
from app.services.budget import BudgetService


def sozdat_kategoriyu(db, family_id, limit=None, tip=TransactionType.EXPENSE, name="Продукты"):
    cat = Category(name=name, type=tip, monthly_limit=limit, family_id=family_id)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


def potratit(db, cat, amount, den=date(2024, 5, 10)):
    db.add(Transaction(amount=Decimal(str(amount)), date=den, category_id=cat.id, family_id=cat.family_id))
    db.commit()


# проверка лимитов (check_category_limit)

def test_bez_limita(db, semya):
    cat = sozdat_kategoriyu(db, semya.id)
    msg = BudgetService(db).check_category_limit(cat.id, semya.id, Decimal("100000"), date(2024, 5, 10))
    assert msg is None


def test_dohod_ne_proveryaetsya(db, semya):
    '''у доходов лимит не считается даже если он есть'''
    cat = sozdat_kategoriyu(db, semya.id, limit=Decimal("100"), tip=TransactionType.INCOME, name="Зарплата")
    msg = BudgetService(db).check_category_limit(cat.id, semya.id, Decimal("5000"), date(2024, 5, 10))
    assert msg is None


def test_vse_normalno(db, semya):
    cat = sozdat_kategoriyu(db, semya.id, limit=Decimal("1000"))
    potratit(db, cat, 100)
    msg = BudgetService(db).check_category_limit(cat.id, semya.id, Decimal("100"), date(2024, 5, 20))
    assert msg is None


def test_pochti_limit(db, semya):
    cat = sozdat_kategoriyu(db, semya.id, limit=Decimal("1000"))
    potratit(db, cat, 800)
    msg = BudgetService(db).check_category_limit(cat.id, semya.id, Decimal("150"), date(2024, 5, 20))
    # 950 из 1000, это больше 90%
    assert "Внимание" in msg
    assert "50" in msg


def test_rovno_90_procentov(db, semya):
    cat = sozdat_kategoriyu(db, semya.id, limit=Decimal("1000"))
    msg = BudgetService(db).check_category_limit(cat.id, semya.id, Decimal("900"), date(2024, 5, 20))
    assert "Внимание" in msg


def test_limit_prevyshen(db, semya):
    cat = sozdat_kategoriyu(db, semya.id, limit=Decimal("1000"))
    potratit(db, cat, 900)
    msg = BudgetService(db).check_category_limit(cat.id, semya.id, Decimal("200"), date(2024, 5, 20))
    assert "Лимит превышен" in msg
    assert "100" in msg


def test_proshliy_mesyac_ne_schitaetsya(db, semya):
    cat = sozdat_kategoriyu(db, semya.id, limit=Decimal("1000"))
    potratit(db, cat, 999, den=date(2024, 4, 30))
    msg = BudgetService(db).check_category_limit(cat.id, semya.id, Decimal("50"), date(2024, 5, 1))
    assert msg is None


def test_chuzhaya_kategoriya(db, semya):
    cat = sozdat_kategoriyu(db, semya.id, limit=Decimal("10"))
    msg = BudgetService(db).check_category_limit(cat.id, semya.id + 100, Decimal("5000"), date(2024, 5, 1))
    assert msg is None


# эндпоинт /budget/progress

def test_progress(client, admin, kategoriya):
    client.post("/api/v1/transactions/", json={"amount": 250, "date": "2024-05-03", "category_id": kategoriya["id"]}, headers=admin)
    # эта в другом месяце, не должна попасть
    client.post("/api/v1/transactions/", json={"amount": 400, "date": "2024-06-01", "category_id": kategoriya["id"]}, headers=admin)

    resp = client.get("/api/v1/budget/progress?year=2024&month=5", headers=admin)
    assert resp.status_code == 200

    data = resp.json()
    assert data["year"] == 2024
    assert data["month"] == 5
    assert len(data["progress_bars"]) == 1

    bar = data["progress_bars"][0]
    assert bar["category_name"] == "Продукты"
    assert Decimal(bar["spent"]) == Decimal("250")
    assert Decimal(bar["remaining"]) == Decimal("750")
    assert bar["percentage"] == 25.0


def test_progress_pustoy_mesyac(client, admin, kategoriya):
    resp = client.get("/api/v1/budget/progress?year=2020&month=1", headers=admin)
    bar = resp.json()["progress_bars"][0]
    assert Decimal(bar["spent"]) == 0
    assert bar["percentage"] == 0


def test_progress_bez_limita_ne_pokazivaet(client, admin):
    client.post("/api/v1/categories/", json={"name": "Разное", "type": "expense"}, headers=admin)
    client.post("/api/v1/categories/", json={"name": "Зарплата", "type": "income", "monthly_limit": 100}, headers=admin)

    resp = client.get("/api/v1/budget/progress?year=2024&month=5", headers=admin)
    assert resp.json()["progress_bars"] == []


def test_progress_sortirovka(client, admin, kategoriya):
    '''сначала должны идти категории где потрачено больше процентов'''
    taksi = client.post("/api/v1/categories/", json={"name": "Такси", "type": "expense", "monthly_limit": 100}, headers=admin).json()
    client.post("/api/v1/transactions/", json={"amount": 100, "date": "2024-05-03", "category_id": kategoriya["id"]}, headers=admin)
    client.post("/api/v1/transactions/", json={"amount": 120, "date": "2024-05-03", "category_id": taksi["id"]}, headers=admin)

    bars = client.get("/api/v1/budget/progress?year=2024&month=5", headers=admin).json()["progress_bars"]
    assert bars[0]["category_name"] == "Такси"
    assert bars[0]["percentage"] == 120.0
    assert Decimal(bars[0]["remaining"]) == Decimal("-20")
    assert bars[1]["category_name"] == "Продукты"


def test_progress_bez_semi(client, registraciya):
    headers = registraciya("odinokiy@mail.ru")
    resp = client.get("/api/v1/budget/progress?year=2024&month=5", headers=headers)
    assert resp.status_code == 400


def test_progress_kriviy_mesyac(client, admin):
    resp = client.get("/api/v1/budget/progress?year=2024&month=13", headers=admin)
    assert resp.status_code == 422
