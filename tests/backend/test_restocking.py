"""
Tests for restocking API endpoints (recommendations and restock order placement).
"""
from datetime import datetime

import pytest

from mock_data import orders


@pytest.fixture(autouse=True)
def restore_orders():
    """Placing a restock order appends to the shared in-memory orders list.
    Restore it after each test so other test modules see the original data."""
    snapshot = list(orders)
    yield
    orders[:] = snapshot


def _recommend(client, budget):
    response = client.get("/api/restocking/recommendations", params={"budget": budget})
    assert response.status_code == 200
    return response.json()


class TestRestockingRecommendations:
    """Test suite for the restock recommendation endpoint."""

    def test_zero_budget_returns_no_lines(self, client):
        """A zero budget cannot buy anything."""
        data = _recommend(client, 0)

        assert data["lines"] == []
        assert data["total_cost"] == 0
        assert data["remaining"] == 0

    def test_negative_budget_rejected(self, client):
        """A negative budget is a bad request."""
        response = client.get("/api/restocking/recommendations", params={"budget": -1})
        assert response.status_code == 400
        assert "negative" in response.json()["detail"].lower()

    def test_total_never_exceeds_budget(self, client):
        """Recommended spend must fit inside the budget and remaining must add up."""
        budget = 5000
        data = _recommend(client, budget)

        assert data["lines"], "expected some recommendations for a 5000 budget"
        assert data["total_cost"] <= budget
        assert abs(data["total_cost"] + data["remaining"] - budget) < 0.01
        line_sum = sum(line["line_cost"] for line in data["lines"])
        assert abs(line_sum - data["total_cost"]) < 0.01

    def test_lines_ordered_by_shortfall_descending(self, client):
        """Largest shortfall is funded first."""
        data = _recommend(client, 100000)
        shortfalls = [line["shortfall"] for line in data["lines"]]

        assert shortfalls == sorted(shortfalls, reverse=True)

    def test_quantity_capped_at_shortfall(self, client):
        """No line recommends more units than the shortfall."""
        data = _recommend(client, 100000)

        for line in data["lines"]:
            assert 1 <= line["quantity"] <= line["shortfall"]
            assert abs(line["line_cost"] - line["quantity"] * line["unit_cost"]) < 0.01

    def test_line_fields_present(self, client):
        """Each line carries the fields the Restocking tab renders."""
        data = _recommend(client, 100000)
        required = {"sku", "name", "category", "trend", "shortfall", "unit_cost",
                    "quantity", "line_cost", "lead_time_days"}

        assert data["lines"]
        for line in data["lines"]:
            assert required.issubset(line.keys())

    def test_lead_time_from_category(self, client):
        """Lead time is looked up by category."""
        data = _recommend(client, 100000)
        expected = {"Circuit Boards": 14, "Sensors": 10, "Actuators": 21,
                    "Controllers": 18, "Power Supplies": 12}

        for line in data["lines"]:
            assert line["lead_time_days"] == expected.get(line["category"], 14)


class TestRestockingOrders:
    """Test suite for placing restock orders."""

    def _valid_payload(self, client, budget=5000):
        lines = _recommend(client, budget)["lines"]
        return {
            "budget": budget,
            "items": [{"sku": line["sku"], "quantity": line["quantity"]} for line in lines],
        }

    def test_place_order_creates_submitted_restock_order(self, client):
        """A valid order is stored as a Submitted restock order with lead time."""
        payload = self._valid_payload(client)
        response = client.post("/api/restocking/orders", json=payload)

        assert response.status_code == 201
        order = response.json()
        assert order["status"] == "Submitted"
        assert order["source"] == "restocking"
        assert order["customer"] == "Internal restock"
        assert order["order_number"].startswith("RST-")
        assert len(order["items"]) == len(payload["items"])

        expected_lead = max(
            line["lead_time_days"] for line in _recommend(client, payload["budget"])["lines"]
        )
        assert order["lead_time_days"] == expected_lead

        order_date = datetime.fromisoformat(order["order_date"])
        delivery = datetime.fromisoformat(order["expected_delivery"])
        assert (delivery - order_date).days == expected_lead

    def test_place_order_total_uses_inventory_prices(self, client):
        """Client-supplied prices are ignored; the total comes from inventory unit costs."""
        payload = self._valid_payload(client)
        order = client.post("/api/restocking/orders", json=payload).json()

        for item in order["items"]:
            assert item["unit_price"] > 0
        calculated = sum(item["quantity"] * item["unit_price"] for item in order["items"])
        assert abs(order["total_value"] - calculated) < 0.01
        assert order["total_value"] <= payload["budget"]

    def test_empty_items_rejected(self, client):
        """An order needs at least one item."""
        response = client.post("/api/restocking/orders", json={"budget": 5000, "items": []})
        assert response.status_code == 400

    def test_unknown_sku_rejected(self, client):
        """SKUs must exist in inventory."""
        payload = {"budget": 5000, "items": [{"sku": "NOPE-999", "quantity": 1}]}
        response = client.post("/api/restocking/orders", json=payload)

        assert response.status_code == 400
        assert "NOPE-999" in response.json()["detail"]

    def test_zero_quantity_rejected(self, client):
        """Quantity must be at least 1."""
        payload = {"budget": 5000, "items": [{"sku": "WDG-001", "quantity": 0}]}
        response = client.post("/api/restocking/orders", json=payload)
        assert response.status_code == 400

    def test_duplicate_sku_rejected(self, client):
        """Each SKU may appear once per order."""
        payload = {"budget": 5000, "items": [
            {"sku": "WDG-001", "quantity": 1},
            {"sku": "WDG-001", "quantity": 2},
        ]}
        response = client.post("/api/restocking/orders", json=payload)
        assert response.status_code == 400

    def test_over_budget_rejected(self, client):
        """The server enforces the budget even if the client does not."""
        payload = {"budget": 100, "items": [{"sku": "WDG-001", "quantity": 10}]}
        response = client.post("/api/restocking/orders", json=payload)

        assert response.status_code == 400
        assert "budget" in response.json()["detail"].lower()

    def test_restock_orders_listed_newest_first(self, client):
        """source=restocking returns only restock orders, newest first."""
        first = client.post("/api/restocking/orders", json=self._valid_payload(client)).json()
        second = client.post("/api/restocking/orders", json=self._valid_payload(client)).json()

        response = client.get("/api/orders", params={"source": "restocking"})
        assert response.status_code == 200
        listed = response.json()
        ids = [order["id"] for order in listed]

        assert ids[:2] == [second["id"], first["id"]]
        assert all(order["source"] == "restocking" for order in listed)

    def test_restock_orders_fetchable_by_id(self, client):
        """A restock order can be fetched through the single-order endpoint."""
        created = client.post("/api/restocking/orders", json=self._valid_payload(client)).json()

        response = client.get(f"/api/orders/{created['id']}")
        assert response.status_code == 200
        assert response.json()["status"] == "Submitted"

    def test_sales_totals_unaffected_by_restock_orders(self, client):
        """Purchases must not change sales order lists, dashboard totals or reports."""
        before = {
            "orders": client.get("/api/orders").json(),
            "dashboard": client.get("/api/dashboard/summary").json(),
            "quarterly": client.get("/api/reports/quarterly").json(),
            "monthly": client.get("/api/reports/monthly-trends").json(),
        }

        client.post("/api/restocking/orders", json=self._valid_payload(client))

        after = {
            "orders": client.get("/api/orders").json(),
            "dashboard": client.get("/api/dashboard/summary").json(),
            "quarterly": client.get("/api/reports/quarterly").json(),
            "monthly": client.get("/api/reports/monthly-trends").json(),
        }

        assert after["orders"] == before["orders"]
        assert after["dashboard"] == before["dashboard"]
        assert after["quarterly"] == before["quarterly"]
        assert after["monthly"] == before["monthly"]

    def test_default_orders_exclude_restock_orders(self, client):
        """The default orders list only contains sales orders."""
        client.post("/api/restocking/orders", json=self._valid_payload(client))

        listed = client.get("/api/orders").json()
        assert all(order.get("source") != "restocking" for order in listed)
