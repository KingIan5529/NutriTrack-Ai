from datetime import date, datetime


def _as_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(value)


def get_nutrition_summary(df, start_date, end_date, calorie_goal=3000):
    if calorie_goal <= 0:
        raise ValueError("Calorie goal must be greater than zero.")

    start_day = _as_date(start_date)
    end_day = _as_date(end_date)
    if start_day > end_day:
        raise ValueError("Start date cannot be after end date.")

    days_logged = len(df)
    total_days = (end_day - start_day).days + 1

    total_calories = int(df["total_calories"].sum()) if days_logged else 0
    total_protein = int(df["total_protein"].sum()) if days_logged else 0
    total_carbs = int(df["total_carbs"].sum()) if days_logged else 0
    total_fat = int(df["total_fat"].sum()) if days_logged else 0

    average_calories = total_calories / days_logged if days_logged else None
    average_protein = total_protein / days_logged if days_logged else None
    average_carbs = total_carbs / days_logged if days_logged else None
    average_fat = total_fat / days_logged if days_logged else None

    days_missing = total_days - days_logged
    logging_consistency = (days_logged / total_days) * 100 if total_days else 0.0
    if days_logged:
        daily_accuracies = (
            100
            - (df["total_calories"] - calorie_goal).abs()
            / calorie_goal
            * 100
        ).clip(lower=0)
        calorie_accuracy = float(daily_accuracies.mean())
    else:
        calorie_accuracy = 0.0

    return {
        "days_logged": days_logged,
        "total_meals": int(df["meal_count"].sum()) if days_logged else 0,
        "total_calories": total_calories,
        "total_protein": total_protein,
        "total_carbs": total_carbs,
        "total_fat": total_fat,
        "average_calories": (
            round(average_calories, 2)
            if average_calories is not None
            else None
        ),
        "average_protein": (
            round(average_protein, 2)
            if average_protein is not None
            else None
        ),
        "average_carbs": (
            round(average_carbs, 2)
            if average_carbs is not None
            else None
        ),
        "average_fat": (
            round(average_fat, 2)
            if average_fat is not None
            else None
        ),
        "total_days": total_days,
        "days_missing": days_missing,
        "logging_consistency": round(logging_consistency, 2),
        "calorie_accuracy": round(calorie_accuracy, 2),
    }


get_nutrition_history = get_nutrition_summary

