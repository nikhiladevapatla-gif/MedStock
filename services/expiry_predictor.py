
from datetime import date


def predict_expiry_risk(medicine, today=None):
    """
    Estimate the quantity likely to remain unsold before expiry.

    Uses historical stock-out transactions when available.
    Otherwise, uses an estimated daily demand based on minimum stock.
    """

    if today is None:
        today = date.today()

    days_to_expiry = (medicine.expiry_date - today).days
    current_stock = medicine.quantity

    # Already expired products.
    if days_to_expiry < 0:
        return {
            "risk": "Expired",
            "risk_percentage": 100,
            "days_to_expiry": days_to_expiry,
            "daily_consumption": 0,
            "expected_sales": 0,
            "expected_leftover": current_stock,
            "forecast_source": "Not Applicable",
            "explanation": "This product has already expired."
        }

    # No stock available.
    if current_stock == 0:
        return {
            "risk": "No Stock",
            "risk_percentage": 0,
            "days_to_expiry": days_to_expiry,
            "daily_consumption": 0,
            "expected_sales": 0,
            "expected_leftover": 0,
            "forecast_source": "Not Applicable",
            "explanation": "No current stock is available."
        }

    # Get stock-out transactions from the last 90 days.
    transactions = [
        transaction
        for transaction in medicine.transactions
        if transaction.transaction_type.upper() == "OUT"
        and transaction.created_at is not None
        and 0 <= (today - transaction.created_at.date()).days <= 90
    ]

    total_out = sum(
        transaction.quantity for transaction in transactions
    )

    # Use historical demand when available.
    if transactions:

        oldest_transaction = min(
            transaction.created_at.date()
            for transaction in transactions
        )

        observation_days = max(
            30, (today - oldest_transaction).days + 1
        )

        observation_days = min(observation_days, 90)

        daily_consumption = total_out / observation_days

        forecast_source = "Historical Forecast"

    # Fallback estimate for products without stock-out history.
    else:

        daily_consumption = max(
            0, medicine.minimum_stock
        ) * 0.10

        forecast_source = "Estimated Forecast"

    # Estimate sales before expiry.
    expected_sales = min(
        current_stock,
        daily_consumption * days_to_expiry
    )

    expected_leftover = max(
        0,
        current_stock - expected_sales
    )

    risk_percentage = (
        expected_leftover / current_stock
    ) * 100

    # Classify expiry risk.
    if risk_percentage > 75:

        risk = "Critical"
        explanation = (
            "Most of the current stock may remain unsold "
            "before the expiry date."
        )

    elif risk_percentage >= 50:

        risk = "High"
        explanation = (
            "A significant quantity may remain unsold "
            "before expiry."
        )

    elif risk_percentage >= 25:

        risk = "Medium"
        explanation = (
            "Some stock may remain unsold before expiry."
        )

    else:

        risk = "Low"
        explanation = (
            "Current consumption estimates indicate that "
            "most stock may be sold before expiry."
        )

    if forecast_source == "Estimated Forecast":
        explanation += (
            " This is a planning estimate based on minimum stock "
            "because no recent stock-out history is available."
        )

    return {
        "risk": risk,
        "risk_percentage": round(risk_percentage, 2),
        "days_to_expiry": days_to_expiry,
        "daily_consumption": round(daily_consumption, 2),
        "expected_sales": round(expected_sales, 2),
        "expected_leftover": round(expected_leftover, 2),
        "forecast_source": forecast_source,
        "explanation": explanation
    }
