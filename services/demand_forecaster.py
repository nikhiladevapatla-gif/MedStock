
from datetime import date


def forecast_medicine_demand(medicine, today=None):
    """
    Forecast demand for 7, 15 and 30 days.

    Uses historical stock-out transactions when available.
    Otherwise, estimates demand using 10% of minimum stock per day.
    """

    if today is None:
        today = date.today()

    # Get stock-out transactions from the last 90 days.
    transactions = [
        transaction
        for transaction in medicine.transactions
        if transaction.transaction_type.upper() == "OUT"
        and transaction.created_at is not None
        and 0 <= (today - transaction.created_at.date()).days <= 90
    ]

    total_consumed = sum(
        transaction.quantity for transaction in transactions
    )

    # Historical demand calculation.
    if transactions:

        oldest_transaction = min(
            transaction.created_at.date()
            for transaction in transactions
        )

        observation_days = max(
            1, (today - oldest_transaction).days + 1
        )

        observation_days = min(observation_days, 90)

        daily_demand = total_consumed / observation_days

        forecast_source = "Historical Forecast"
        reliability = "Based on recorded stock-out transactions"

    # Fallback estimate when no stock-out history exists.
    else:

        daily_demand = max(0, medicine.minimum_stock) * 0.10

        observation_days = 0

        forecast_source = "Estimated Forecast"
        reliability = "Planning estimate; no stock-out history available"

    # Forecast future demand.
    forecast_7_days = round(daily_demand * 7, 2)
    forecast_15_days = round(daily_demand * 15, 2)
    forecast_30_days = round(daily_demand * 30, 2)

    # Calculate estimated shortages.
    shortage_7_days = round(
        max(0, forecast_7_days - medicine.quantity), 2
    )

    shortage_15_days = round(
        max(0, forecast_15_days - medicine.quantity), 2
    )

    shortage_30_days = round(
        max(0, forecast_30_days - medicine.quantity), 2
    )

    # Determine replenishment status.
    if daily_demand == 0:

        status = "Low Demand"
        recommendation = "No estimated demand based on available information."

    elif medicine.quantity < forecast_7_days:

        status = "Reorder Required"
        recommendation = (
            f"Estimated shortage of {shortage_7_days} units "
            "over the next 7 days."
        )

    elif medicine.quantity < forecast_15_days:

        status = "Reorder Soon"
        recommendation = (
            "Current stock may not be sufficient for the next 15 days."
        )

    else:

        status = "Sufficient Stock"
        recommendation = (
            "Current stock appears sufficient for estimated short-term demand."
        )

    if forecast_source == "Estimated Forecast":
        recommendation += " Demand is estimated using minimum stock."

    return {
        "daily_demand": round(daily_demand, 2),
        "forecast_7_days": forecast_7_days,
        "forecast_15_days": forecast_15_days,
        "forecast_30_days": forecast_30_days,
        "shortage_7_days": shortage_7_days,
        "shortage_15_days": shortage_15_days,
        "shortage_30_days": shortage_30_days,
        "total_consumed": total_consumed,
        "observation_days": observation_days,
        "forecast_source": forecast_source,
        "reliability": reliability,
        "status": status,
        "recommendation": recommendation
    }
