from database import get_daily_nutrition_history
from datetime import date, datetime


def _as_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(value)


def get_nutrition_summary(start_date, end_date, calorie_goal=3000):
    if calorie_goal <= 0:
        raise ValueError("Calorie goal must be greater than zero.")

    start_day = _as_date(start_date)
    end_day = _as_date(end_date)
    if start_day > end_day:
        raise ValueError("Start date cannot be after end date.")

    history = get_daily_nutrition_history(
        start_day.isoformat(),
        end_day.isoformat(),
    )

    days_logged = len(history)

    total_calories = sum(day["total_calories"] for day in history)
    total_protein = sum(day["total_protein"] for day in history)
    total_carbs = sum(day["total_carbs"] for day in history)
    total_fat = sum(day["total_fat"] for day in history)

    average_calories = total_calories / days_logged if days_logged else 0.0
    average_protein = total_protein / days_logged if days_logged else 0.0
    average_carbs = total_carbs / days_logged if days_logged else 0.0
    average_fat = total_fat / days_logged if days_logged else 0.0

    total_days = (end_day - start_day).days + 1
    days_missing = total_days - days_logged
    logging_consistency = (days_logged / total_days) * 100 if total_days else 0.0
    daily_accuracies = [
        max(
            0,
            100
            - (
                abs(day["total_calories"] - calorie_goal)
                / calorie_goal
            )
            * 100,
        )
        for day in history
    ]
    calorie_accuracy = (
        sum(daily_accuracies) / days_logged if days_logged else 0.0
    )

    return {
        "days_logged": days_logged,
        "total_meals": sum(day["meal_count"] for day in history),
        "total_calories": total_calories,
        "total_protein": total_protein,
        "total_carbs": total_carbs,
        "total_fat": total_fat,
        "average_calories": round(average_calories, 2),
        "average_protein": round(average_protein, 2),
        "average_carbs": round(average_carbs, 2),
        "average_fat": round(average_fat, 2),
        "total_days": total_days,
        "days_missing": days_missing,
        "logging_consistency": round(logging_consistency, 2),
        "calorie_accuracy": round(calorie_accuracy, 2),
    }


get_nutrition_history = get_nutrition_summary



