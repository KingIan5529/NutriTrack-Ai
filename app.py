import streamlit as st
import pandas as pd
import plotly.express as px
from database import (
    init_db,
    add_meal,
    get_lifetime_calories,
    get_meal,
    delete_meal,
    edit_meal,
    get_meal_dates,
)
from datetime import date, timedelta
from database import get_meals_by_date
from analytics import get_nutrition_summary
from database import get_daily_nutrition_history



LIFETIME_CALORIE_GOAL = 1_000_000
NUTRIENT_COLORS = {
    "Calories": "#22C55E",
    "Protein": "#3B82F6",
    "Carbohydrates": "#22C55E",
    "Fat": "#FACC15",
}


def lifetime_meter_state(calories):
    if calories >= LIFETIME_CALORIE_GOAL:
        return "#22C55E", "Achieved"
    if calories <= 350_000:
        return "#EF4444", "Early stage (red)"
    if calories <= 700_000:
        return "#FACC15", "Midway (yellow)"
    return "#22C55E", "Final stretch (green)"


def render_progress_meter(value, goal, color, alt, width="stretch"):
    st.echarts_chart(
        {
            "animation": False,
            "grid": {"left": 0, "right": 0, "top": 0, "bottom": 0},
            "xAxis": {"type": "value", "min": 0, "max": goal, "show": False},
            "yAxis": {"type": "category", "data": ["Progress"], "show": False},
            "series": [
                {
                    "type": "bar",
                    "data": [min(value, goal)],
                    "barWidth": 10,
                    "showBackground": True,
                    "backgroundStyle": {"color": "rgba(128, 128, 128, 0.25)"},
                    "itemStyle": {"color": color, "borderRadius": 5},
                    "silent": True,
                }
            ],
        },
        width=width,
        height=28,
        alt=alt,
    )


# Page configuration
st.set_page_config(
    page_title="NutriTrack Ai", 
    page_icon=":apple:", 
    layout="wide"
    
)

# dialog for confirming meal deletion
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

success_message = st.session_state.pop("success_message", None)
if success_message:
    st.success(success_message)

#------------
st.divider()

lifetime_calories = get_lifetime_calories()
lifetime_color, lifetime_stage = lifetime_meter_state(lifetime_calories)
with st.container(width="content"):
    st.metric("Lifetime Calories Consumed", f"{lifetime_calories:,} kcal")
    render_progress_meter(
        lifetime_calories,
        LIFETIME_CALORIE_GOAL,
        lifetime_color,
        alt=(
            f"Lifetime calorie progress: {lifetime_calories:,} of "
            f"{LIFETIME_CALORIE_GOAL:,} kcal"
        ),
        width=320,
    )
    st.caption(
        f"{lifetime_calories:,} / {LIFETIME_CALORIE_GOAL:,} kcal · {lifetime_stage}"
    )
    if lifetime_calories >= LIFETIME_CALORIE_GOAL:
        st.success("Achievement unlocked: 1,000,000 lifetime calories!")

#meal entry form
st.header("Log A Meal")

selected_date = st.date_input(
    "Meal and dashboard date",
    value=date.today(),
    max_value=date.today(),
    help="New meals will be saved to this date.",
)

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
    normalized_name = meal_name.strip()
    if normalized_name:
        meal = {
            "name": normalized_name,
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
            meal["fat"],
            selected_date.isoformat(),
        )
        st.session_state["success_message"] = "Meal successfully added!"
        st.session_state["management_meal_date"] = selected_date.isoformat()
        st.rerun()
    else:
        st.error("Please enter a meal name")

meals_df = pd.DataFrame(
    get_meals_by_date(selected_date.isoformat()),
    columns=["id", "name", "calories", "protein", "carbs", "fat", "created_at"],
)




#------------
st.divider()




#header for the main section
st.header("Welcome to NutriTrack Ai!")

#variable declarations
calorie_goal = 3000
calories_consumed = int(meals_df["calories"].sum())
calories_remaining = max(calorie_goal - calories_consumed, 0)
calorie_completion = calories_consumed / calorie_goal * 100
protein_goal = 220
protein_consumed = int(meals_df["protein"].sum())
carbohydrate_goal = 328
carbohydrates_consumed = int(meals_df["carbs"].sum())
fat_goal = 90
fat_consumed = int(meals_df["fat"].sum())

st.subheader("Daily calorie tracker")

st.echarts_chart(
    {
        "series": [
            {
                "type": "gauge",
                "startAngle": 90,
                "endAngle": -270,
                "min": 0,
                "max": 100,
                "radius": "90%",
                "pointer": {"show": False},
                "axisLine": {
                    "lineStyle": {
                        "width": 12,
                        "color": [[1, "rgba(128, 128, 128, 0.2)"]],
                    }
                },
                "progress": {
                    "show": True,
                    "width": 12,
                    "roundCap": calorie_completion > 0,
                    "itemStyle": {"color": NUTRIENT_COLORS["Calories"]},
                },
                "axisTick": {"show": False},
                "splitLine": {"show": False},
                "axisLabel": {"show": False},
                "detail": {"show": False},
                "title": {"show": False},
                "data": [{"value": min(calorie_completion, 100)}],
            },
            {
                "type": "gauge",
                "min": 0,
                "max": calorie_goal,
                "radius": "70%",
                "axisLine": {"show": False},
                "pointer": {"show": False},
                "progress": {"show": False},
                "axisTick": {"show": False},
                "splitLine": {"show": False},
                "axisLabel": {"show": False},
                "detail": {
                    "valueAnimation": False,
                    "formatter": f"{calories_remaining:,} kcal",
                    "fontSize": 22,
                    "offsetCenter": [0, "-20%"],
                },
                "title": {
                    "show": True,
                    "fontSize": 12,
                    "offsetCenter": [0, "5%"],
                },
                "data": [
                    {
                        "value": calories_remaining,
                        "name": f"of {calorie_goal:,} kcal",
                    }
                ],
            },
            {
                "type": "gauge",
                "min": 0,
                "max": max(round(calorie_completion), 100),
                "radius": "70%",
                "axisLine": {"show": False},
                "pointer": {"show": False},
                "progress": {"show": False},
                "axisTick": {"show": False},
                "splitLine": {"show": False},
                "axisLabel": {"show": False},
                "title": {"show": False},
                "detail": {
                    "valueAnimation": False,
                    "formatter": f"{round(calorie_completion)}% complete",
                    "fontSize": 14,
                    "offsetCenter": [0, "35%"],
                },
                "data": [{"value": round(calorie_completion)}],
            },
        ]
    },
    height=300,
    alt=(
        f"{calories_remaining:,} calories remaining of a {calorie_goal:,} calorie "
        f"daily goal; {calorie_completion:.0f}% complete"
    ),
)
st.metric("Calories Consumed", f"{calories_consumed:,} kcal")

st.divider()

st.header("Macronutrient Intake")

for label, consumed, goal, label_color in (
    ("Protein", protein_consumed, protein_goal, NUTRIENT_COLORS["Protein"]),
    (
        "Carbohydrates",
        carbohydrates_consumed,
        carbohydrate_goal,
        NUTRIENT_COLORS["Carbohydrates"],
    ),
    ("Fats", fat_consumed, fat_goal, NUTRIENT_COLORS["Fat"]),
):
    macro_col, completion_col = st.columns([4, 1], vertical_alignment="center")
    completion = consumed / goal
    with macro_col:
        st.metric(f"{label} Consumed", f"{consumed:,} g")
        render_progress_meter(
            consumed,
            goal,
            label_color,
            alt=f"{label}: {consumed:,} of {goal:,} grams consumed",
        )
        st.caption(
            f"Daily {label.lower()} goal remaining: {max(goal - consumed, 0):,} g"
        )
    with completion_col:
        st.metric(f"{label} completion", f"{completion:.0%}")

st.divider()

st.header("Analytics")

# Period selection for analytics
period = st.segmented_control(
    "History Period",
    options=[7, 14, 30, 90],
    format_func=lambda days: f"Last {days} days",
    default=7,
    required=True,
)

# Plotly Charting
today = date.today()
weekly_start = today - timedelta(days=6)
monthly_start = today - timedelta(days=29)
chart_start = today - timedelta(days=period - 1)
history_start = today - timedelta(days=max(period, 30) - 1)

history = get_daily_nutrition_history(
    history_start.isoformat(),
    today.isoformat(),
)
df = pd.DataFrame(history)

if df.empty:
    chart_df = df
    weekly_df = df
    monthly_df = df
else:
    chart_df = df[df["meal_date"] >= chart_start.isoformat()]
    weekly_df = df[df["meal_date"] >= weekly_start.isoformat()]
    monthly_df = df[df["meal_date"] >= monthly_start.isoformat()]

selected_metric = st.segmented_control(
    "Nutritional Metric",
    options=["Calories", "Protein", "Carbohydrates", "Fat"],
    default="Calories",
    required=True,
)
metric_config = {
    "Calories": ("total_calories", "kcal", calorie_goal),
    "Protein": ("total_protein", "g", protein_goal),
    "Carbohydrates": ("total_carbs", "g", carbohydrate_goal),
    "Fat": ("total_fat", "g", fat_goal),
}
selected_column, selected_unit, selected_goal = metric_config[selected_metric]
selected_color = NUTRIENT_COLORS[selected_metric]

if not chart_df.empty:
    chart_df = chart_df.copy()
    chart_df["meal_date"] = pd.to_datetime(chart_df["meal_date"], format="%Y-%m-%d")

    fig = px.bar(
        chart_df,
        x="meal_date",
        y=selected_column,
        title=f"Daily {selected_metric.lower()} over the last {period} days",
        labels={
            "meal_date": "Date",
            selected_column: f"{selected_metric} ({selected_unit})",
        }
    )
    fig.update_traces(
        width=86_400_000 * 0.8,
        marker_color=selected_color,
    )
    fig.update_xaxes(
        type="date",
        range=[
            (pd.Timestamp(chart_start) - pd.Timedelta(hours=12)).isoformat(),
            (pd.Timestamp(today) + pd.Timedelta(hours=12)).isoformat(),
        ],
    )
    fig.add_hline(
        y=selected_goal,
        line_dash="dash",
        line_color="white",
        annotation_text=f"{selected_goal:,} {selected_unit}",
    )
    fig.update_traces(
        hovertemplate=f"%{{y:,.0f}} {selected_unit}<extra></extra>"
    )
    fig.update_layout(
        hovermode="closest",
        hoveranywhere=True
    )
    
    fig.update_yaxes(
        side="left",
        showspikes=True,
        spikemode="across",
        spikesnap="cursor",
        spikedash="dot",
        spikecolor="gray",
        spikethickness=1,
    )
    st.plotly_chart(
        fig,
        width="stretch",
        alt=f"Daily {selected_metric.lower()} logged over the last {period} days",
    )

else:
    st.info(f"No meals logged in the last {period} days.")

with st.expander("Preview chart data"):
    st.dataframe(
        chart_df,
        alt=f"Daily nutrition totals used by the {period}-day chart",
    )

weekly_summary = get_nutrition_summary(weekly_df, weekly_start, today)
monthly_summary = get_nutrition_summary(monthly_df, monthly_start, today)

weekly_calorie_col, monthly_calorie_col = st.columns(2)
weekly_average_display =(
    f"{weekly_summary['average_calories']:,.0f}"
    if weekly_summary["days_logged"] > 0
    else "N/A"
)
with weekly_calorie_col:
    st.metric(
        "7-day calorie average",
        weekly_average_display,
    )
    st.caption("kcal/day")
with monthly_calorie_col:
    monthly_average = monthly_summary["average_calories"]
    st.metric(
        "30-day calorie average",
        f"{monthly_average:,.1f}" if monthly_average is not None else "N/A",
    )
    st.caption("kcal/day")

weekly_accuracy_col, monthly_accuracy_col = st.columns(2)
with weekly_accuracy_col:
    if weekly_summary["days_logged"] == 0:
        st.metric("Weekly goal accuracy", "N/A")
    else:
        st.metric(
            "Weekly goal accuracy",
            f"{weekly_summary['calorie_accuracy']:.1f}%",
        )
with monthly_accuracy_col:
    if monthly_summary["days_logged"] == 0:
        st.metric("Monthly goal accuracy", "N/A")
    else:
        st.metric(
            "Monthly goal accuracy",
            f"{monthly_summary['calorie_accuracy']:.1f}%",
        )

st.divider()

st.subheader("Logging consistency")
for label, summary in (
    ("Last 7 days", weekly_summary),
    ("Last 30 days", monthly_summary),
):
    label_col, summary_col = st.columns([1, 1], vertical_alignment="center")
    with label_col:
        st.markdown(f"**{label}**")
    with summary_col:
        st.markdown(
            f"{summary['days_logged']} / {summary['total_days']} days · "
            f"{summary['logging_consistency']:.0f}%"
        )
    render_progress_meter(
        summary["logging_consistency"],
        100,
        "#22C55E",
        alt=(
            f"{label}: {summary['days_logged']} of {summary['total_days']} "
            f"days logged, {summary['logging_consistency']:.0f}%"
        ),
    )

st.divider()

st.subheader("Average daily macronutrients")
st.caption("Daily averages over the last 30 days compared with your daily goals.")
for label, average, goal, label_color in (
    (
        "Protein",
        monthly_summary["average_protein"],
        protein_goal,
        NUTRIENT_COLORS["Protein"],
    ),
    (
        "Carbohydrates",
        monthly_summary["average_carbs"],
        carbohydrate_goal,
        NUTRIENT_COLORS["Carbohydrates"],
    ),
    ("Fat", monthly_summary["average_fat"], fat_goal, NUTRIENT_COLORS["Fat"]),
):
    label_col, intake_col = st.columns([1, 1], vertical_alignment="center")
    with label_col:
        st.markdown(f"**{label}**")
    with intake_col:
        if average is None:
            st.markdown(f"N/A (no meals logged) / {goal:,} g/day")
        else:
            st.markdown(f"{average:,.1f} g/day / {goal:,} g/day")
            render_progress_meter(
                average,
                goal,
                label_color,
                alt=f"Average daily {label.lower()}: {average:,.1f} of {goal:,} grams",
            )

#------------
st.divider()
#------------

st.header("Meal History")

if not meals_df.empty:
    st.dataframe(
        meals_df,
        hide_index=True,
        alt=f"Meals logged on {selected_date.strftime('%B %d, %Y')}",
    )

else:
    st.info("No meals logged yet.")

with st.container(border=True):
    st.subheader("Manage meals", icon=":material/manage_search:")
    st.caption("Choose a meal date, then select a meal by its ID.")

    meal_dates = get_meal_dates()
    if meal_dates:
        date_col, meal_col = st.columns([1, 2], vertical_alignment="bottom")
        with date_col:
            management_date = st.selectbox(
                "Meal date",
                options=meal_dates,
                index=(
                    meal_dates.index(selected_date.isoformat())
                    if selected_date.isoformat() in meal_dates
                    else 0
                ),
                format_func=lambda meal_date: date.fromisoformat(
                    meal_date
                ).strftime("%B %d, %Y"),
                key="management_meal_date",
            )

        management_meals = get_meals_by_date(management_date)
        meal_options = {meal["id"]: meal for meal in management_meals}

        with meal_col:
            selected_meal_id = st.selectbox(
                "Select a meal by ID",
                options=list(meal_options),
                format_func=lambda meal_id: (
                    f"ID {meal_id} · {meal_options[meal_id]['name']} · "
                    f"{meal_options[meal_id]['calories']:,} kcal"
                ),
                key=f"management_meal_id_{management_date}",
            )

        action_col, _ = st.columns([1, 2])
        with action_col:
            if st.button(
                "Delete selected meal",
                icon=":material/delete:",
                key="delete_selected_meal",
            ):
                confirm_meal_deletion(
                    selected_meal_id,
                    meal_options[selected_meal_id]["name"],
                )

        meal_to_edit = get_meal(selected_meal_id)
        if meal_to_edit:
            with st.expander("Edit selected meal", icon=":material/edit:"):
                with st.form(f"edit_meal_form_{selected_meal_id}"):
                    edited_name = st.text_input(
                        "Meal name",
                        value=meal_to_edit["name"],
                        key=f"edited_meal_name_{selected_meal_id}",
                    )
                    edited_calories = st.number_input(
                        "Calories",
                        min_value=0,
                        step=1,
                        value=meal_to_edit["calories"],
                        key=f"edited_meal_calories_{selected_meal_id}",
                    )
                    edited_protein = st.number_input(
                        "Protein (g)",
                        min_value=0,
                        step=1,
                        value=meal_to_edit["protein"],
                        key=f"edited_meal_protein_{selected_meal_id}",
                    )
                    edited_carbs = st.number_input(
                        "Carbohydrates (g)",
                        min_value=0,
                        step=1,
                        value=meal_to_edit["carbs"],
                        key=f"edited_meal_carbs_{selected_meal_id}",
                    )
                    edited_fat = st.number_input(
                        "Fat (g)",
                        min_value=0,
                        step=1,
                        value=meal_to_edit["fat"],
                        key=f"edited_meal_fat_{selected_meal_id}",
                    )
                    save_changes = st.form_submit_button(
                        "Save changes",
                        key=f"save_edited_meal_{selected_meal_id}",
                    )

                if save_changes:
                    normalized_name = edited_name.strip()
                    if normalized_name:
                        edit_meal(
                            selected_meal_id,
                            normalized_name,
                            edited_calories,
                            edited_protein,
                            edited_carbs,
                            edited_fat,
                        )
                        st.session_state["success_message"] = (
                            "Meal successfully updated!"
                        )
                        st.rerun()
                    else:
                        st.error("Please enter a meal name")
        else:
            st.warning("The selected meal is no longer available. Refresh and try again.")
    else:
        st.caption("No meals to manage yet.")




