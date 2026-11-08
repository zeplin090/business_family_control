from datetime import date
from decimal import Decimal

import pytest

from app.services.analytics import AnalyticsService


def tranzakciya(client, headers, category_id, amount, data):
    client.post("/api/v1/transactions/", json={
        "amount": amount,
        "date": data,
        "category_id": category_id
    }, headers=headers)


@pytest.fixture
def zarplata(client, admin):
    return client.post("/api/v1/categories/", json={"name": "Зарплата", "type": "income"}, headers=admin).json()


def test_diapazon_dat(db):
    service = AnalyticsService(db)
    assert service._get_date_range(2024, 2) == (date(2024, 2, 1), date(2024, 2, 29))
    assert service._get_date_range(2023, 2) == (date(2023, 2, 1), date(2023, 2, 28))
    assert service._get_date_range(2024, 12) == (date(2024, 12, 1), date(2024, 12, 31))


def test_monthly(client, admin, kategoriya, zarplata):
    tranzakciya(client, admin, zarplata["id"], 50000, "2024-05-05")
    tranzakciya(client, admin, kategoriya["id"], 300, "2024-05-10")
    tranzakciya(client, admin, kategoriya["id"], 200, "2024-05-31")
    # другой месяц
    tranzakciya(client, admin, kategoriya["id"], 7777, "2024-06-01")

    resp = client.get("/api/v1/analytics/monthly?year=2024&month=5", headers=admin)
    assert resp.status_code == 200

    data = resp.json()
    assert Decimal(data["total_income"]) == Decimal("50000")
    assert Decimal(data["total_expense"]) == Decimal("500")

    assert len(data["expense_by_category"]) == 1
    assert data["expense_by_category"][0]["category_name"] == "Продукты"
    assert Decimal(data["expense_by_category"][0]["amount"]) == Decimal("500")
    assert data["income_by_category"][0]["category_name"] == "Зарплата"

    assert len(data["transactions"]) == 3
    # сортировка от новых к старым
    assert data["transactions"][0]["date"] == "2024-05-31"
    assert data["transactions"][0]["author_name"] == "Папа"


def test_monthly_pusto(client, admin):
    resp = client.get("/api/v1/analytics/monthly?year=2024&month=5", headers=admin)
    data = resp.json()
    assert Decimal(data["total_income"]) == 0
    assert Decimal(data["total_expense"]) == 0
    assert data["income_by_category"] == []
    assert data["expense_by_category"] == []
    assert data["transactions"] == []


def test_monthly_chuzhie_ne_popadayut(client, admin, kategoriya, chuzhoy):
    tranzakciya(client, admin, kategoriya["id"], 300, "2024-05-10")

    resp = client.get("/api/v1/analytics/monthly?year=2024&month=5", headers=chuzhoy)
    assert Decimal(resp.json()["total_expense"]) == 0
    assert resp.json()["transactions"] == []


def test_members(client, admin, member, chuzhoy):
    resp = client.get("/api/v1/analytics/members", headers=admin)
    assert resp.status_code == 200

    imena = [m["full_name"] for m in resp.json()]
    # сортировка по имени, Петрова тут быть не должно
    assert imena == ["Мама", "Папа"]


def test_filter_po_avtoru(client, admin, member, kategoriya):
    tranzakciya(client, admin, kategoriya["id"], 100, "2024-05-10")
    tranzakciya(client, member, kategoriya["id"], 200, "2024-05-11")
    tranzakciya(client, member, kategoriya["id"], 300, "2024-05-12")

    members = client.get("/api/v1/analytics/members", headers=admin).json()
    mama_id = [m["id"] for m in members if m["full_name"] == "Мама"][0]

    resp = client.get(f"/api/v1/analytics/filter?author_id={mama_id}", headers=admin)
    assert resp.status_code == 200
    assert len(resp.json()) == 2
    for t in resp.json():
        assert t["author_name"] == "Мама"


def test_filter_po_datam(client, admin, kategoriya):
    tranzakciya(client, admin, kategoriya["id"], 100, "2024-01-15")
    tranzakciya(client, admin, kategoriya["id"], 200, "2024-03-15")
    tranzakciya(client, admin, kategoriya["id"], 300, "2024-05-15")

    resp = client.get("/api/v1/analytics/filter?start_date=2024-02-01&end_date=2024-04-30", headers=admin)
    assert len(resp.json()) == 1
    assert resp.json()[0]["date"] == "2024-03-15"

    resp = client.get("/api/v1/analytics/filter?start_date=2024-02-01", headers=admin)
    assert len(resp.json()) == 2


def test_filter_bez_parametrov(client, admin, kategoriya):
    tranzakciya(client, admin, kategoriya["id"], 100, "2024-01-15")
    tranzakciya(client, admin, kategoriya["id"], 200, "2024-03-15")

    resp = client.get("/api/v1/analytics/filter", headers=admin)
    assert len(resp.json()) == 2
    assert resp.json()[0]["type"] == "expense"
    assert resp.json()[0]["category_name"] == "Продукты"
