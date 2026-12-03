
from datetime import date, datetime, timedelta
from types import SimpleNamespace

from services.expiry_predictor import predict_expiry_risk


def create_medicine(
    quantity=100,
    days_to_expiry=30,
    transactions=None,
    minimum_stock=10
):
    today = date.today()

    return SimpleNamespace(
        quantity=quantity,
        minimum_stock=minimum_stock,
        expiry_date=today + timedelta(days=days_to_expiry),
        transactions=transactions or []
    )


def create_transaction(quantity, days_ago):
    return SimpleNamespace(
        transaction_type="OUT",
        quantity=quantity,
        created_at=datetime.now().replace(
            tzinfo=None
        ) - timedelta(days=days_ago)
    )


def test_expired_product():
    medicine = create_medicine(days_to_expiry=-5)

    result = predict_expiry_risk(medicine)

    assert result["risk"] == "Expired"
    assert result["risk_percentage"] == 100


def test_no_stock_product():
    medicine = create_medicine(quantity=0)

    result = predict_expiry_risk(medicine)

    assert result["risk"] == "No Stock"
    assert result["risk_percentage"] == 0


def test_product_without_transaction_history():
    medicine = create_medicine(
        quantity=100,
        days_to_expiry=30,
        transactions=[],
        minimum_stock=10
    )

    result = predict_expiry_risk(medicine)

    assert result["forecast_source"] == "Estimated Forecast"
    assert result["daily_consumption"] == 1
    assert result["expected_sales"] == 30
    assert result["expected_leftover"] == 70
    assert result["risk_percentage"] == 70
    assert result["risk"] == "High"


def test_critical_expiry_risk():
    medicine = create_medicine(
        quantity=100,
        days_to_expiry=30,
        transactions=[
            create_transaction(10, 10)
        ]
    )

    result = predict_expiry_risk(medicine)

    assert result["risk"] == "Critical"
    assert result["forecast_source"] == "Historical Forecast"


def test_low_expiry_risk():
    medicine = create_medicine(
        quantity=100,
        days_to_expiry=90,
        transactions=[
            create_transaction(90, 30)
        ]
    )

    result = predict_expiry_risk(medicine)

    assert result["risk"] == "Low"
    assert result["forecast_source"] == "Historical Forecast"


def test_zero_minimum_stock_without_history():
    medicine = create_medicine(
        quantity=100,
        days_to_expiry=30,
        transactions=[],
        minimum_stock=0
    )

    result = predict_expiry_risk(medicine)

    assert result["daily_consumption"] == 0
    assert result["expected_leftover"] == 100
    assert result["risk"] == "Critical"
