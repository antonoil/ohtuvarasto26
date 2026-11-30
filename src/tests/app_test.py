"""Tests for the warehouse web application."""

# Pytest fixtures are passed as parameters, which pylint considers shadowing.
# pylint: disable=redefined-outer-name

import pytest

from src.app import create_app


@pytest.fixture
def web_client():
    """Return a test client with an isolated warehouse collection."""
    app = create_app()
    app.config.update(TESTING=True, SECRET_KEY="test-key")
    with app.test_client() as test_client:
        yield test_client


def test_home_page_shows_empty_warehouse_list(web_client):
    """The front page explains that there are no warehouses yet."""
    response = web_client.get("/")

    assert response.status_code == 200
    assert "Varastoja ei ole vielä luotu" in response.get_data(as_text=True)


def test_create_and_list_multiple_warehouses(web_client):
    """The list includes each warehouse and its initial balance."""
    web_client.post(
        "/warehouses", data={"name": "Kylmävarasto", "volume": "20"}
    )
    web_client.post("/warehouses", data={"name": "Hylly", "volume": "10"})

    response = web_client.get("/")
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "Kylmävarasto" in page
    assert "Hylly" in page
    assert "Saldo: 0 / 20" in page


@pytest.mark.parametrize(
    "form_data",
    [
        {"name": "", "volume": "10"},
        {"name": "Varasto", "volume": "0"},
        {"name": "Varasto", "volume": "not-a-number"},
        {"name": "Varasto", "volume": "inf"},
    ],
)
def test_invalid_warehouse_is_not_created(web_client, form_data):
    """Invalid name or capacity values do not create a warehouse."""
    web_client.post("/warehouses", data=form_data)

    response = web_client.get("/")
    page = response.get_data(as_text=True)
    assert "Varastoja ei ole vielä luotu" in page
    assert "Anna varastolle nimi" in page


def test_stock_can_be_added_and_removed(web_client):
    """Stock can be added and subsequently removed from a warehouse."""
    web_client.post("/warehouses", data={"name": "Päähalli", "volume": "10"})

    web_client.post("/warehouses/1/add", data={"amount": "8"})
    response = web_client.get("/")
    assert "Saldo: 8 / 10" in response.get_data(as_text=True)

    web_client.post("/warehouses/1/remove", data={"amount": "3"})
    response = web_client.get("/")
    assert "Saldo: 5 / 10" in response.get_data(as_text=True)


def test_warehouse_balance_can_be_set_directly(web_client):
    """The current stock can be replaced, including setting it to zero."""
    web_client.post("/warehouses", data={"name": "Päähalli", "volume": "10"})

    web_client.post("/warehouses/1/set", data={"amount": "7.5"})
    response = web_client.get("/")
    assert "Saldo: 7.5 / 10" in response.get_data(as_text=True)

    web_client.post("/warehouses/1/set", data={"amount": "0"})
    response = web_client.get("/")
    assert "Saldo: 0 / 10" in response.get_data(as_text=True)


@pytest.mark.parametrize("amount", ["-1", "11", "nan", "nope"])
def test_invalid_direct_balance_does_not_change_stock(web_client, amount):
    """A direct balance must be finite and within warehouse capacity."""
    web_client.post("/warehouses", data={"name": "Päähalli", "volume": "10"})
    web_client.post("/warehouses/1/add", data={"amount": "4"})

    web_client.post("/warehouses/1/set", data={"amount": amount})

    response = web_client.get("/")
    assert "Saldo: 4 / 10" in response.get_data(as_text=True)


def test_stock_operations_validate_amounts(web_client):
    """Invalid quantities are rejected without modifying stock."""
    web_client.post("/warehouses", data={"name": "Päähalli", "volume": "10"})

    for invalid_amount in ("-1", "0", "nope", "nan"):
        web_client.post("/warehouses/1/add", data={"amount": invalid_amount})

    response = web_client.get("/")
    page = response.get_data(as_text=True)
    assert "Saldo: 0 / 10" in page
    assert "Anna positiivinen määrä" in page


def test_unknown_warehouse_returns_not_found(web_client):
    """Unknown warehouse IDs return HTTP 404."""
    response = web_client.post("/warehouses/99/add", data={"amount": "1"})

    assert response.status_code == 404
