import sqlite3
from pathlib import Path
from datetime import datetime

DB_NAME = str(Path(__file__).resolve().parent / "nutrition.db")

# Database initialization function to create the meals table if it doesn't exist
def init_db():
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS meals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            calories INTEGER NOT NULL,
            protein INTEGER NOT NULL,
            carbs INTEGER NOT NULL,
            fat INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()

# Create a table for storing user information
def add_meal(name, calories, protein, carbs, fat, meal_date=None):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    if meal_date is None:
        cursor.execute("""
            INSERT INTO meals (
            name, calories, protein, carbs, fat)
            VALUES (?, ?, ?, ?, ?)
        """, (name, calories, protein, carbs, fat))
    else:
        cursor.execute("""
            INSERT INTO meals (
            name, calories, protein, carbs, fat, created_at)
            VALUES (?, ?, ?, ?, ?, datetime(? || ' 12:00:00', 'utc'))
        """, (name, calories, protein, carbs, fat, meal_date))

    connection.commit()
    connection.close()

# Get_Meals function to retrieve all meals from the database
def get_meals():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM meals
        ORDER BY id DESC
    """)

    meals = [dict(row) for row in cursor.fetchall()]

    connection.close()
    
    return meals

# Get the calories from all meals, independent of the selected dashboard date
def get_lifetime_calories():
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("SELECT COALESCE(SUM(calories), 0) FROM meals")
    calories = cursor.fetchone()[0]

    connection.close()

    return calories

# Get a single meal from the database by its unique ID
def get_meal(meal_id):
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()
    cursor.execute("""
        SELECT * FROM meals
        WHERE id = ?
    """, (meal_id,))

    meal = cursor.fetchone()
    connection.close()

    return dict(meal) if meal else None

# Delete a meal from the database by its ID
def delete_meal(meal_id):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM meals
        WHERE id = ?
    """, (meal_id,))

    connection.commit()
    connection.close()

# Edit a meal in the database by its ID
def edit_meal(meal_id, name, calories, protein, carbs, fat):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE meals
        SET name = ?, calories = ?, protein = ?, carbs = ?, fat = ?
        WHERE id = ?
    """, (name, calories, protein, carbs, fat, meal_id))

    connection.commit()
    connection.close()
    
# Date-filtered fatabse function to retrieve meals within a specific date range
def get_meals_by_date(selected_date):
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM meals
        WHERE DATE(created_at, 'localtime') = ?
        ORDER BY id DESC
    """, (selected_date,)
    )

    meals = cursor.fetchall()

    connection.close()

    return [dict(meal) for meal in meals]

# Function to retrieve all unique meal dates from the database
def get_meal_dates():
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT DISTINCT DATE(created_at, 'localtime')
        FROM meals
        ORDER BY 1 DESC
    """)
    meal_dates = [row[0] for row in cursor.fetchall()]

    connection.close()

    return meal_dates

# Function to retrieve daily nutrition history from the database
def get_daily_nutrition_history(start_date, end_date):
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            DATE(created_at, 'localtime') AS meal_date,
            SUM(calories) AS total_calories,
            SUM(protein) AS total_protein,
            SUM(carbs) AS total_carbs,
            SUM(fat) AS total_fat,
            COUNT(*) AS meal_count
        FROM meals
        WHERE DATE(created_at, 'localtime') BETWEEN ? AND ?
        GROUP BY DATE(created_at, 'localtime')
        ORDER BY meal_date ASC
    """, (start_date, end_date)
    )

    results = cursor.fetchall()
    connection.close()

    return [dict(row) for row in results]














#Main guard to initialize the database when the script is run directly
if __name__ == "__main__":
    init_db()

    print("Database initialized successfully.")

