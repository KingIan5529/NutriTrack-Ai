import streamlit as st
from database import init_db, add_meal, get_meals, get_meal, delete_meal, edit_meal

st.set_page_config(
    page_title="NutriTrack Ai", 
    page_icon=":apple:", 
    layout="wide"
    
)


@st.dialog("Confirm meal deletion")
def confirm_meal_deletion(meal_id, meal_name):
    st.write(f"Delete **{meal_name}** (ID {meal_id})? This action cannot be undone.")

    confirm_col, cancel_col = st.columns(2)
    if confirm_col.button("Delete meal", type="primary", key="confirm_meal_deletion"):
        delete_meal(meal_id)
        st.rerun()

    if cancel_col.button("Cancel", key="cancel_meal_deletion"):
        st.rerun()


init_db()  # Initialize the database and create the meals table if it doesn't exist


#Top of the page
st.title("NutriTrack Ai")
st.caption("Intelligent Nutrition Tracking and Analysis")

#------------
st.divider()

#meal entry form
st.header("Log A Meal")

with st.form("meal__entry"):
    meal_name = st.text_input("Meal Name")

    calories = st.number_input(
        "Calories", 
        min_value=0, 
        step=1
    )

    protein = st.number_input(
        "Protein (g)",
        min_value=0,
        step=1
    )

    carbs = st.number_input(
        "Carbohydrates (g)",
        min_value=0,
        step=1
    )

    fat = st.number_input(
        "Fat (g)",
        min_value=0,
        step=1
    )

    submitted = st.form_submit_button("Add Meal")


#Process the form submission
if submitted:
    if meal_name.strip():
        meal = {
            "name": meal_name,
            "calories": calories,
            "protein": protein,
            "carbs": carbs,
            "fat": fat
        }

        
        add_meal(
            meal["name"],
            meal["calories"],
            meal["protein"],
            meal["carbs"],
            meal["fat"]
        )
        st.success("Meal successfully added!")
    else:
        st.error("Please enter a meal name")
        
meals = get_meals()

#------------
st.divider()



#header for the main section
st.header("Welcome to NutriTrack Ai!")

#variable declarations
calorie_goal = 3000
calories_consumed = sum(
    meal["calories"] for meal in meals
)
protein_goal = 220
protein_consumed = sum(
    meal["protein"] for meal in meals
)
carbohydrate_goal = 328
carbohydrates_consumed = sum(
    meal["carbs"] for meal in meals
)
fat_goal = 90
fat_consumed = sum(
    meal["fat"] for meal in meals
)


#metrics for calories and protein (prog bar)
st.metric("Calories Consumed", calories_consumed)
st.progress(min(calories_consumed / calorie_goal, 1.0))  # Ensure progress does not exceed 100%


#under the progress bar, display the daily calorie goal
st.write(f"Daily Calorie Goal: {calorie_goal - calories_consumed} kcal")
st.write(f"Goal completion: {calories_consumed / calorie_goal:.1%}")

st.divider()

st.header("Macronutrient Intake")

#metrics for protein consumed and progress bar
st.metric("Protein Consumed", protein_consumed)
st.progress(min(protein_consumed / protein_goal, 1.0))  

#under the progress bar, display the daily protein goal
st.write(f"Daily Protein Goal: {protein_goal - protein_consumed} g")
st.write(f"Goal completion: {protein_consumed / protein_goal:.1%}")

#metrics for C+F and progress bar
st.metric("Carbohydrates Consumed", carbohydrates_consumed)
st.progress(min(carbohydrates_consumed / carbohydrate_goal, 1.0))
st.write(f"Daily Carbohydrate Goal: {carbohydrate_goal - carbohydrates_consumed} g")
st.write(f"Goal completion: {carbohydrates_consumed / carbohydrate_goal:.1%}")


st.metric("Fats Consumed", fat_consumed)
st.progress(min(fat_consumed / fat_goal, 1.0))
st.write(f"Daily Fat Goal: {fat_goal - fat_consumed } g")
st.write(f"Goal completion: {fat_consumed / fat_goal:.1%}")

#------------
st.divider()
#------------

st.header("Meal History")

if meals:
    st.dataframe(meals)

else:
    st.info("No meals logged yet.")

st.subheader("Manage Meals")

if meals:
    meal_options = {
        meal["id"]: f"ID {meal['id']} - {meal['name']} - {meal['calories']} kcal"
        for meal in meals
    }

    selected_meal_id = st.selectbox(
        "Select a meal",
        options=list(meal_options.keys()),
        format_func=lambda meal_id: meal_options[meal_id],
        key="selected_meal_id"
    )

    if st.button("Delete Selected Meal", key="delete_selected_meal"):
        selected_meal = get_meal(selected_meal_id)
        if selected_meal:
            confirm_meal_deletion(selected_meal_id, selected_meal["name"])

    meal_to_edit = get_meal(selected_meal_id)

    if meal_to_edit:
        st.subheader("Edit Selected Meal")

        with st.form(f"edit_meal_form_{selected_meal_id}"):
            edited_name = st.text_input(
                "Meal Name",
                value=meal_to_edit["name"],
                key=f"edited_meal_name_{selected_meal_id}"
            )
            edited_calories = st.number_input(
                "Calories",
                min_value=0,
                step=1,
                value=meal_to_edit["calories"],
                key=f"edited_meal_calories_{selected_meal_id}"
            )
            edited_protein = st.number_input(
                "Protein (g)",
                min_value=0,
                step=1,
                value=meal_to_edit["protein"],
                key=f"edited_meal_protein_{selected_meal_id}"
            )
            edited_carbs = st.number_input(
                "Carbohydrates (g)",
                min_value=0,
                step=1,
                value=meal_to_edit["carbs"],
                key=f"edited_meal_carbs_{selected_meal_id}"
            )
            edited_fat = st.number_input(
                "Fat (g)",
                min_value=0,
                step=1,
                value=meal_to_edit["fat"],
                key=f"edited_meal_fat_{selected_meal_id}"
            )
            save_changes = st.form_submit_button(
                "Save Changes",
                key=f"save_edited_meal_{selected_meal_id}"
            )

        if save_changes:
            if edited_name.strip():
                edit_meal(
                    selected_meal_id,
                    edited_name.strip(),
                    edited_calories,
                    edited_protein,
                    edited_carbs,
                    edited_fat
                )
                st.success("Meal successfully updated!")
                st.rerun()
            else:
                st.error("Please enter a meal name")




