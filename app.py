
import streamlit as st
from datetime import date, datetime, time

st.set_page_config(page_title="OutOfClass?!", page_icon="🎯")

st.title("OutOfClass?!")
st.caption("im bored gng")

LOCATIONS = ["InfoHub", "Field", "Atrium", "Other"]
CATEGORIES = ["Sports", "Board/Card Games", "Study/Homework", "Other"]

# Store activities for the current session
if "activities" not in st.session_state:
    st.session_state.activities = []

# Create activity form
with st.form("new_activity_form"):
    st.subheader("Create New Activity")

    name = st.text_input("Activity Name (max 30 characters)")
    activity_date = st.date_input(
        "Activity Date",
        min_value=date.today(),
        value=date.today()
    )
    activity_time = st.time_input(
        "Activity Time",
        value=time(15, 45)
    )
    about = st.text_input("About (optional, max 100 characters)")

    location = st.pills("Location", LOCATIONS, selection_mode="single")
    category = st.pills("Category", CATEGORIES, selection_mode="single")

    submitted = st.form_submit_button("Create Activity 👍")

if submitted:
    errors = []

    name = name.strip()
    about = about.strip()

    if not name:
        errors.append("Activity name is required.")
    elif len(name) > 30:
        errors.append("Activity name must be 30 characters or fewer.")

    if len(about) > 100:
        errors.append("About must be 100 characters or fewer.")

    if not location:
        errors.append("Please select a location.")

    if not category:
        errors.append("Please select a category.")

    activity_datetime = datetime.combine(activity_date, activity_time)

    if activity_datetime < datetime.now():
        errors.append("The activity cannot be scheduled in the past.")

    if errors:
        for error in errors:
            st.error(error)
    else:
        new_activity = {
            "name": name,
            "date": activity_date.strftime("%d/%m/%Y"),
            "time": activity_time.strftime("%H:%M"),
            "about": about,
            "location": location,
            "category": category
        }

        st.session_state.activities.append(new_activity)

        st.success(f"Activity '{name}' created successfully!")

# Display created activities
st.divider()
st.subheader("Activities")

if not st.session_state.activities:
    st.info("No activities created yet. Be the first!")
else:
    for activity in reversed(st.session_state.activities):
        with st.container(border=True):
            st.markdown(f"### {activity['name']}")
            st.write(
                f"📅 {activity['date']}  |  "
                f"🕒 {activity['time']}"
            )
            st.write(
                f"📍 {activity['location']}  |  "
                f"🏷️ {activity['category']}"
            )

            if activity["about"]:
                st.caption(activity["about"])
