
from services.demand_forecaster import forecast_medicine_demand


def generate_redistribution_advice(
    medicine,
    locations,
    today=None
):
    """
    Generate advisory-only stock redistribution recommendations.

    Each location must contain:
    - name
    - quantity

    Original inventory is never modified.
    """

    if not locations or len(locations) < 2:
        return {
            "status": "NO TRANSFER",
            "reason": "At least two locations are required.",
            "recommendations": [],
            "location_analysis": []
        }

    forecast = forecast_medicine_demand(medicine, today=today)
    daily_demand = forecast["daily_demand"]

    location_analysis = []

    for location in locations:

        name = location["name"]
        quantity = max(0, int(location["quantity"]))

        # Estimate 15-day demand.
        estimated_demand = daily_demand * 15

        # Maintain an additional 15-day safety reserve.
        safety_stock = estimated_demand

        required_stock = estimated_demand + safety_stock

        original_surplus = max(
            0, quantity - required_stock
        )

        original_shortage = max(
            0, required_stock - quantity
        )

        location_analysis.append({
            "location": name,
            "current_stock": quantity,
            "estimated_15_day_demand": round(
                estimated_demand, 2
            ),
            "safety_stock": round(safety_stock, 2),

            # Original values remain unchanged for display.
            "surplus": round(original_surplus, 2),
            "shortage": round(original_shortage, 2),

            # Separate working values for transfer calculations.
            "remaining_surplus": original_surplus,
            "remaining_shortage": original_shortage
        })

    donors = [
        location for location in location_analysis
        if location["remaining_surplus"] > 0
    ]

    receivers = [
        location for location in location_analysis
        if location["remaining_shortage"] > 0
    ]

    recommendations = []

    for receiver in receivers:

        for donor in donors:

            if donor["remaining_surplus"] <= 0:
                continue

            transfer_quantity = min(
                donor["remaining_surplus"],
                receiver["remaining_shortage"]
            )

            if transfer_quantity <= 0:
                continue

            recommendations.append({
                "from": donor["location"],
                "to": receiver["location"],
                "quantity": int(transfer_quantity),
                "reason": (
                    "Donor location has stock above its estimated "
                    "demand and safety reserve."
                )
            })

            donor["remaining_surplus"] -= transfer_quantity
            receiver["remaining_shortage"] -= transfer_quantity

    if recommendations:

        status = "TRANSFER RECOMMENDED"

        reason = (
            "Surplus stock can help meet shortages at other "
            "locations while maintaining the estimated safety reserve."
        )

    else:

        status = "NO TRANSFER"

        reason = (
            "No safe redistribution opportunity was identified."
        )

    # Remove internal working values from the displayed analysis.
    for location in location_analysis:
        location.pop("remaining_surplus")
        location.pop("remaining_shortage")

    return {
        "status": status,
        "reason": reason,
        "forecast_source": forecast["forecast_source"],
        "location_analysis": location_analysis,
        "recommendations": recommendations
    }
