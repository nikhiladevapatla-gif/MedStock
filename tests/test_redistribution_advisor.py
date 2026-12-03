
from types import SimpleNamespace

from services.redistribution_advisor import (
    generate_redistribution_advice
)


def create_medicine(quantity=100, minimum_stock=10):
    return SimpleNamespace(
        quantity=quantity,
        minimum_stock=minimum_stock,
        transactions=[]
    )


def test_transfer_recommended():
    medicine = create_medicine()

    locations = [
        {"name": "Pharmacy A", "quantity": 100},
        {"name": "Pharmacy B", "quantity": 5}
    ]

    result = generate_redistribution_advice(medicine, locations)

    assert result["status"] == "TRANSFER RECOMMENDED"
    assert len(result["recommendations"]) > 0

    recommendation = result["recommendations"][0]

    assert recommendation["from"] == "Pharmacy A"
    assert recommendation["to"] == "Pharmacy B"
    assert recommendation["quantity"] > 0


def test_no_transfer_when_stock_is_balanced():
    medicine = create_medicine()

    locations = [
        {"name": "Pharmacy A", "quantity": 40},
        {"name": "Pharmacy B", "quantity": 40}
    ]

    result = generate_redistribution_advice(medicine, locations)

    assert result["status"] == "NO TRANSFER"
    assert result["recommendations"] == []


def test_no_transfer_with_insufficient_locations():
    medicine = create_medicine()

    locations = [
        {"name": "Pharmacy A", "quantity": 100}
    ]

    result = generate_redistribution_advice(medicine, locations)

    assert result["status"] == "NO TRANSFER"
    assert result["recommendations"] == []


def test_original_inventory_is_not_modified():
    medicine = create_medicine(quantity=100)

    locations = [
        {"name": "Pharmacy A", "quantity": 100},
        {"name": "Pharmacy B", "quantity": 5}
    ]

    generate_redistribution_advice(medicine, locations)

    assert medicine.quantity == 100
    assert locations[0]["quantity"] == 100
    assert locations[1]["quantity"] == 5
