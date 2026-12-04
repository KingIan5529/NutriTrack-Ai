import streamlit as st

st.set_page_config(
    page_title="NutriTrack Ai", 
    page_icon=":apple:", 
    layout="wide"
)

#Top of the page
st.title("NutriTrack Ai")
st.caption("Intelligent Nutrition Tracking and Analysis")

#------------
st.divider()

#header for the main section
st.header("Welcome to NutriTrack Ai!")

#variable declarations
calorie_goal = 3000
calories_consumed = 1500
protein_goal = 220
protein_consumed = 110
carbohydrate_goal = 328
carbohydrates_consumed = 164
fat_goal = 90
fats_consumed = 45


#metrics for calories and protein (prog bar)
st.metric("Calories Consumed", calories_consumed)
st.progress(min(calories_consumed / calorie_goal, 1.0))  # Ensure progress does not exceed 100%


#under the progress bar, display the daily calorie goal
st.write(f"Daily Calorie Goal: {calorie_goal} kcal")

st.divider()

st.header("Macronutrient Intake")

#metrics for protein consumed and progress bar
st.metric("Protein Consumed", protein_consumed)
st.progress(min(protein_consumed / protein_goal, 1.0))  # Ensure progress does not exceed 100%


#under the progress bar, display the daily protein goal
st.write(f"Daily Protein Goal: {protein_goal} g")


#metrics for C+F and progress bar
st.metric("Carbohydrates Consumed", carbohydrates_consumed)
st.progress(min(carbohydrates_consumed / carbohydrate_goal, 1.0))
st.write(f"Daily Carbohydrate Goal: {carbohydrate_goal} g")

st.metric("Fats Consumed", fats_consumed)
st.progress(min(fats_consumed / fat_goal, 1.0))
st.write(f"Daily Fat Goal: {fat_goal} g")


#under the progress bar, display the daily carbohydrate and fat goals


