
from datetime import date, datetime, timedelta
from types import SimpleNamespace

from services.demand_forecaster import forecast_medicine_demand


def create_medicine(quantity, transactions, minimum_stock=10):
    return SimpleNamespace(
        quantity=quantity,
        minimum_stock=minimum_stock,
        transactions=transactions
    )


def create_transaction(quantity, days_ago=0):
    return SimpleNamespace(
        transaction_type="OUT",
        quantity=quantity,
        created_at=datetime.now() - timedelta(days=days_ago)
    )


def test_no_transaction_history():
    medicine = create_medicine(50, [], minimum_stock=10)

    result = forecast_medicine_demand(medicine)

    assert result["forecast_source"] == "Estimated Forecast"
    assert result["daily_demand"] == 1
    assert result["forecast_7_days"] == 7
    assert result["forecast_15_days"] == 15
    assert result["forecast_30_days"] == 30
    assert result["status"] == "Sufficient Stock"


def test_demand_forecast_calculation():
    today = date.today()

    medicine = create_medicine(
        100,
        [
            create_transaction(30, 29),
            create_transaction(30, 0)
        ]
    )

    result = forecast_medicine_demand(medicine, today=today)

    assert result["total_consumed"] == 60
    assert result["observation_days"] == 30
    assert result["daily_demand"] == 2
    assert result["forecast_7_days"] == 14
    assert result["forecast_15_days"] == 30
    assert result["forecast_30_days"] == 60
    assert result["forecast_source"] == "Historical Forecast"


def test_reorder_required():
    medicine = create_medicine(
        5,
        [
            create_transaction(30, 29),
            create_transaction(30, 0)
        ]
    )

    result = forecast_medicine_demand(medicine)

    assert result["status"] == "Reorder Required"
    assert result["shortage_7_days"] == 9


def test_reorder_soon():
    medicine = create_medicine(
        20,
        [
            create_transaction(30, 29),
            create_transaction(30, 0)
        ]
    )

    result = forecast_medicine_demand(medicine)

    assert result["status"] == "Reorder Soon"


def test_sufficient_stock():
    medicine = create_medicine(
        100,
        [
            create_transaction(30, 29),
            create_transaction(30, 0)
        ]
    )

    result = forecast_medicine_demand(medicine)

    assert result["status"] == "Sufficient Stock"


def test_low_demand():
    medicine = create_medicine(
        50,
        [
            create_transaction(1, 0)
        ]
    )

    result = forecast_medicine_demand(medicine)

    assert result["status"] == "Sufficient Stock"
    assert result["daily_demand"] > 0


def test_zero_minimum_stock_without_history():
    medicine = create_medicine(50, [], minimum_stock=0)

    result = forecast_medicine_demand(medicine)

    assert result["daily_demand"] == 0
    assert result["status"] == "Low Demand"
    assert result["forecast_source"] == "Estimated Forecast"
