
import streamlit as st
from datetime import date, datetime, time, timedelta
import uuid
import random

st.set_page_config(
    page_title="OutOfClass?!",
    page_icon="🎯",
    layout="wide"
)

# ---------------- CONFIG ----------------

LOCATIONS = ["InfoHub", "Field", "Atrium", "Other"]

CATEGORIES = [
    "Sports",
    "Board/Card Games",
    "Study/Homework",
    "Creative",
    "Chill",
    "Other"
]

INTERESTS = [
    "Badminton", "Basketball", "Chess", "Games",
    "Gym", "Music", "Drawing", "Study",
    "Running", "Volleyball", "Coding", "Chill"
]

# ---------------- SESSION STATE ----------------

defaults = {
    "activities": [],
    "user_name": "Student",
    "user_interests": [],
    "page": "Discover"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

user = st.session_state.user_name


# ---------------- HELPERS ----------------

def get_activity_datetime(activity):
    return datetime.combine(
        date.fromisoformat(activity["date"]),
        time.fromisoformat(activity["time"])
    )


def is_active(activity):
    now = datetime.now()
    start = get_activity_datetime(activity)
    end = start + timedelta(hours=activity["duration"])

    return start <= now <= end


def is_upcoming(activity):
    return get_activity_datetime(activity) > datetime.now()


def can_view(activity):
    visibility = activity["visibility"]

    if visibility == "School-wide":
        return True

    if visibility == "Friends-only":
        return (
            user == activity["creator"]
            or user in activity["participants"]
        )

    if visibility == "Invite-only":
        return (
            user == activity["creator"]
            or user in activity["participants"]
        )

    return False


def activity_card(activity):
    creator = activity["creator"]
    participants = activity["participants"]
    joined = user in participants
    is_creator = user == creator

    start = get_activity_datetime(activity)

    if is_active(activity):
        status = "🟢 Happening now"
    elif is_upcoming(activity):
        status = "🔵 Coming up"
    else:
        status = "⚫ Finished"

    with st.container(border=True):
        st.caption(status)

        st.subheader(activity["name"])

        st.write(
            f"📅 {start.strftime('%d %b')} · "
            f"🕒 {start.strftime('%H:%M')}"
        )

        st.write(
            f"📍 {activity['location']} · "
            f"🏷️ {activity['category']}"
        )

        st.write(
            f"👥 {len(participants)}"
            + (
                f"/{activity['capacity']} participants"
                if activity["capacity"] > 0
                else " participants"
            )
        )

        st.caption(
            f"Created by {creator} · {activity['visibility']}"
        )

        if activity["about"]:
            st.write(activity["about"])

        if activity["visibility"] == "Invite-only":
            st.caption("🔒 Invite-only activity")

        if is_creator:
            st.info("You created this activity.")

        elif joined:
            if st.button(
                "Leave Activity",
                key=f"leave_{activity['id']}"
            ):
                activity["participants"].remove(user)
                st.rerun()

        elif is_upcoming(activity) or is_active(activity):
            if (
                activity["capacity"] > 0
                and len(participants) >= activity["capacity"]
            ):
                st.warning("This activity is full.")

            elif st.button(
                "Join Activity",
                key=f"join_{activity['id']}"
            ):
                activity["participants"].append(user)
                st.success("You're in!")
                st.rerun()


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.title("OutOfClass?!")
    st.caption("im bored gng")

    st.divider()

    st.subheader("Your Profile")

    new_name = st.text_input(
        "Display name",
        value=st.session_state.user_name
    )

    if new_name.strip():
        st.session_state.user_name = new_name.strip()

    st.divider()

    page = st.radio(
        "Navigation",
        ["Discover", "Create", "My Activities", "Profile"]
    )

    st.session_state.page = page


# ---------------- DISCOVER ----------------

if page == "Discover":

    st.title("I'm so bored gng?")
    st.caption("Find something to do with people around you.")

    # Boredom button
    if st.button("🎲 I'm bored. Find something for me!"):
        suggestions = [
            a for a in st.session_state.activities
            if can_view(a)
            and (is_active(a) or is_upcoming(a))
            and (
                not st.session_state.user_interests
                or a["category"] in st.session_state.user_interests
                or a["category"] == "Other"
            )
            and user not in a["participants"]
            and a["creator"] != user
        ]

        if suggestions:
            st.session_state["suggested_activity"] = random.choice(
                suggestions
            )
        else:
            st.session_state["suggested_activity"] = None

    if "suggested_activity" in st.session_state:
        suggestion = st.session_state.suggested_activity

        if suggestion:
            st.success(
                f"Try: {suggestion['name']} "
                f"at {suggestion['location']}!"
            )
        else:
            st.info(
                "No suitable activities right now. "
                "Maybe start your own?"
            )

    st.divider()

    # Filters
    st.subheader("Find activities")

    col1, col2, col3 = st.columns(3)

    with col1:
        time_filter = st.selectbox(
            "When?",
            ["All", "Happening Now", "Next 30 Minutes",
             "Next Hour", "After School"]
        )

    with col2:
        category_filter = st.selectbox(
            "Category",
            ["All"] + CATEGORIES
        )

    with col3:
        location_filter = st.selectbox(
            "Location",
            ["All"] + LOCATIONS
        )

    # Feed filtering
    visible_activities = [
        a for a in st.session_state.activities
        if can_view(a)
        and (is_active(a) or is_upcoming(a))
    ]

    now = datetime.now()

    if time_filter == "Happening Now":
        visible_activities = [
            a for a in visible_activities if is_active(a)
        ]

    elif time_filter == "Next 30 Minutes":
        visible_activities = [
            a for a in visible_activities
            if now <= get_activity_datetime(a)
            <= now + timedelta(minutes=30)
        ]

    elif time_filter == "Next Hour":
        visible_activities = [
            a for a in visible_activities
            if now <= get_activity_datetime(a)
            <= now + timedelta(hours=1)
        ]

    elif time_filter == "After School":
        visible_activities = [
            a for a in visible_activities
            if get_activity_datetime(a).hour >= 14
        ]

    if category_filter != "All":
        visible_activities = [
            a for a in visible_activities
            if a["category"] == category_filter
        ]

    if location_filter != "All":
        visible_activities = [
            a for a in visible_activities
            if a["location"] == location_filter
        ]

    visible_activities.sort(
        key=get_activity_datetime
    )

    st.divider()

    st.subheader("Activities around school")

    if not visible_activities:
        st.info(
            "Nothing happening right now. "
            "Be the first to create an activity!"
        )

    for activity in visible_activities:
        activity_card(activity)


# ---------------- CREATE ----------------

elif page == "Create":

    st.title("Start something.")
    st.caption("Can't find anything? Create your own activity.")

    with st.form("create_activity"):

        name = st.text_input(
            "Activity Name",
            max_chars=30,
            placeholder="Anyone down for badminton?"
        )

        activity_date = st.date_input(
            "Date",
            min_value=date.today(),
            value=date.today()
        )

        activity_time = st.time_input(
            "Time",
            value=time(15, 45)
        )

        duration = st.selectbox(
            "Duration",
            [30, 45, 60, 90, 120],
            format_func=lambda x: f"{x} minutes"
        )

        about = st.text_input(
            "Description (optional)",
            max_chars=100
        )

        location = st.selectbox(
            "Location",
            LOCATIONS
        )

        category = st.selectbox(
            "Category",
            CATEGORIES
        )

        visibility = st.selectbox(
            "Who can join?",
            [
                "School-wide",
                "Friends-only",
                "Invite-only"
            ]
        )

        capacity = st.number_input(
            "Maximum participants (0 = unlimited)",
            min_value=0,
            max_value=100,
            value=0
        )

        submitted = st.form_submit_button(
            "Create Activity Yessir",
            use_container_width=True
        )

    if submitted:

        errors = []

        if not name.strip():
            errors.append("Activity name is required.")

        if len(name.strip()) > 30:
            errors.append("Name must be 30 characters or fewer.")

        if len(about.strip()) > 100:
            errors.append("Description must be 100 characters or fewer.")

        activity_datetime = datetime.combine(
            activity_date,
            activity_time
        )

        if activity_datetime < datetime.now():
            errors.append("Activity cannot be in the past.")

        if errors:
            for error in errors:
                st.error(error)

        else:
            new_activity = {
                "id": str(uuid.uuid4()),
                "name": name.strip(),
                "date": activity_date.isoformat(),
                "time": activity_time.isoformat(),
                "duration": duration / 60,
                "about": about.strip(),
                "location": location,
                "category": category,
                "visibility": visibility,
                "capacity": int(capacity),
                "creator": user,
                "participants": []
            }

            st.session_state.activities.append(
                new_activity
            )

            st.success("Activity created successfully!")
            st.session_state.page = "Discover"
            st.rerun()


# ---------------- MY ACTIVITIES ----------------

elif page == "My Activities":

    st.title("My Activities")

    joined = [
        a for a in st.session_state.activities
        if user in a["participants"]
    ]

    created = [
        a for a in st.session_state.activities
        if a["creator"] == user
    ]

    tab1, tab2 = st.tabs(
        ["Joined", "Created"]
    )

    with tab1:
        if not joined:
            st.info("You haven't joined any activities yet.")

        for activity in joined:
            activity_card(activity)

    with tab2:
        if not created:
            st.info("You haven't created any activities yet.")

        for activity in created:
            activity_card(activity)


# ---------------- PROFILE ----------------

elif page == "Profile":

    st.title("Make it yours")

    st.subheader("Your interests")

    st.caption(
        "Choose what you enjoy. "
        "We'll use this to recommend activities."
    )

    selected = st.multiselect(
        "Select interests",
        INTERESTS,
        default=st.session_state.user_interests
    )

    if st.button("Save Interests"):
        st.session_state.user_interests = selected
        st.success("Interests saved!")

    st.divider()

    st.subheader("Your Stats")

    created_count = sum(
        1 for a in st.session_state.activities
        if a["creator"] == user
    )

    joined_count = sum(
        1 for a in st.session_state.activities
        if user in a["participants"]
    )

    col1, col2 = st.columns(2)

    col1.metric("Activities Created", created_count)
    col2.metric("Activities Joined", joined_count)

    st.divider()

    st.caption(
        "OutOfClass?! · Find something to do."
    )
