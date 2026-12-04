import streamlit as st

st.set_page_config(
    page_title="NutriTrack Ai", 
    page_icon=":apple:", 
    layout="wide"
    
)
if "meals" not in st.session_state:
        st.session_state.meals = []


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
        "Pretein (g)",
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

        st.session_state.meals.append(meal)
        st.success("Meal successfully added!")
    else:
        st.error("Please enter a meal name")
        


#------------
st.divider()



#header for the main section
st.header("Welcome to NutriTrack Ai!")

#variable declarations
calorie_goal = 3000
calories_consumed = sum(
    meal["calories"] for meal in st.session_state.meals
)
protein_goal = 220
protein_consumed = sum(
    meal["protein"] for meal in st.session_state.meals
)
carbohydrate_goal = 328
carbohydrates_consumed = sum(
    meal["carbs"] for meal in st.session_state.meals
)
fat_goal = 90
fat_consumed = sum(
    meal["fat"] for meal in st.session_state.meals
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

if st.session_state.meals:
    st.dataframe( st.session_state.meals)

else:
    st.info("No meals logged yet.")



