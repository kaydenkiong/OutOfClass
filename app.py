import streamlit as st
from datetime import date, datetime, time, timedelta
import uuid
import random

st.set_page_config(page_title="OutOfClass?!", page_icon="O", layout="wide")

#finally we got better style rn
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

:root {
    --paper: #F4F0E6;
    --paper-deep: #E8E1D2;
    --ink: #211D2B;
    --muted: #756E79;
    --acid: #D9FF43;
    --coral: #FF654F;
    --blue: #5a6fcc;
    --line: #D6CEBE;
}
.stApp { background:var(--paper); color:var(--ink); }
.block-container { max-width:1180px; padding-top:2.35rem; padding-bottom:4rem; }
h1, h2, h3, h4 {
    font-family:'Space Grotesk', sans-serif !important;
    color:var(--ink) !important;
}
h1 { letter-spacing:-.075em !important; font-weight:700 !important; line-height:.98 !important; }
h2 { letter-spacing:-.05em !important; font-weight:700 !important; }
h3 { letter-spacing:-.04em !important; font-weight:600 !important; }
p, label, .stMarkdown { font-family:'Space Grotesk', sans-serif; color:var(--ink); }
.stCaption, small, [data-testid="stCaptionContainer"] {
    font-family:'IBM Plex Mono', monospace !important;
    color:var(--muted) !important; font-size:.72rem !important;
    letter-spacing:.035em;
}
section[data-testid="stSidebar"] {
    background:var(--paper-deep); border:0;
}
section[data-testid="stSidebar"] .block-container { padding-top:1.5rem; }
section[data-testid="stSidebar"] h2 {
    font-family:'Space Grotesk', sans-serif !important;
    font-size:1.55rem !important; letter-spacing:-.07em !important;
}
.stButton > button, .stFormSubmitButton > button {
    border-radius:3px !important; border:1.5px solid var(--ink) !important;
    background:var(--ink) !important; color: #FFFFFF !important;
    padding:.58rem 1rem; font-family:'Space Grotesk',sans-serif !important;
    font-weight:600; box-shadow:none !important; transition:transform .12s ease, background .12s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    background:var(--blue) !important; border-color:var(--blue) !important;
    color:white !important; transform:translateY(-1px);
}
.stButton > button[kind="secondary"] { background:transparent !important; color:var(--ink) !important; }
div[data-testid="stVerticalBlockBorderWrapper"] { border:0 !important; box-shadow:none !important; }
div[data-testid="stMetric"] { background:transparent; border:0; padding:0; }
.stTextInput input, .stSelectbox div[data-baseweb="select"], .stDateInput input,
.stTimeInput input, .stNumberInput input, .stMultiSelect div[data-baseweb="select"] {
    border-radius:3px !important; background:#5a6fcc !important;
}
.stTextInput label,
.stSelectbox label,
.stDateInput label,
.stTimeInput label,
.stNumberInput label,
.stRadio label,
.stMultiSelect label {
    color: #FFFFFF !important;
}
hr { border-color:var(--line) !important; }
div[data-testid="stRadio"] label, div[data-testid="stCheckbox"] label { font-family:'Space Grotesk',sans-serif; }
[data-testid="stRadio"] [aria-checked="true"] { color:var(--blue) !important; }
[data-testid="stProgressBar"] > div > div { background:var(--acid) !important; }
[data-testid="stAlert"] {
    background:#211D2B;
    border:0;
    border-radius:3px;
    color:#FFFFFF !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] div,
[data-testid="stAlert"] span {
    color:#FFFFFF !important;
}
</style>
""", unsafe_allow_html=True)

LOCATIONS = ["InfoHub", "Field", "Atrium", "Other"]
CATEGORIES = ["Sports", "Board/Card Games", "Study/Homework", "Creative", "Chill", "Other"]
INTERESTS = ["Badminton", "Basketball", "Chess", "Games", "Gym", "Music",
              "Drawing", "Study", "Running", "Volleyball", "Coding", "Chill"]

for key, default in {
    "activities": [], "user_name": "Student", "user_interests": [],
    "page": "Discover", "suggested_id": None
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

user = st.session_state.user_name


def activity_start(activity):
    return datetime.combine(date.fromisoformat(activity["date"]),
                            time.fromisoformat(activity["time"]))


def activity_end(activity):
    return activity_start(activity) + timedelta(minutes=activity["duration"])


def is_active(activity):
    now = datetime.now()
    return activity_start(activity) <= now <= activity_end(activity)


def is_upcoming(activity):
    return activity_start(activity) > datetime.now()


def can_view(activity):
    if activity["visibility"] == "School-wide":
        return True
    return user == activity["creator"] or user in activity["participants"]


def activity_row(activity):
    start = activity_start(activity)
    creator = activity["creator"]
    participants = activity["participants"]
    joined = user in participants
    owner = user == creator

    if is_active(activity):
        status = "HAPPENING NOW"
    elif is_upcoming(activity):
        status = "UPCOMING"
    else:
        status = "ENDED"

    left, right = st.columns([4, 1], vertical_alignment="center")
    with left:
        st.caption(f"{status}  /  {activity['category'].upper()}")
        st.markdown(f"### {activity['name']}")
        st.write(f"{start.strftime('%a, %d %b · %H:%M')}  —  {activity['duration']} min")
        st.caption(f"{activity['location']}  ·  Hosted by {creator}  ·  {activity['visibility']}")
        if activity["about"]:
            st.write(activity["about"])
        st.caption(f"{len(participants)} joined" + (f" / {activity['capacity']} max" if activity["capacity"] else ""))
    with right:
        if owner:
            st.caption("YOUR ACTIVITY")
        elif joined:
            if st.button("Leave", key=f"leave_{activity['id']}"):
                participants.remove(user)
                st.rerun()
        elif is_upcoming(activity) or is_active(activity):
            full = activity["capacity"] and len(participants) >= activity["capacity"]
            if full:
                st.caption("FULL")
            elif st.button("Join", key=f"join_{activity['id']}"):
                participants.append(user)
                st.rerun()
    st.divider()


# Sidebar navigation in kayden btw
with st.sidebar:
    st.markdown("## OutOfClass?!")
    st.caption("A little less dead time.")
    st.divider()
    name = st.text_input("Display name", value=st.session_state.user_name, max_chars=24)
    if name.strip() and name.strip() != st.session_state.user_name:
        st.session_state.user_name = name.strip()
        user = name.strip()
    page = st.radio(" ", ["Discover", "Create", "My Activities", "Profile"], label_visibility="collapsed")
    st.session_state.page = page
    st.divider()
    st.caption("Find something to do with people around you.")

# Discover cuz why not
if page == "Discover":
    st.markdown("<div style='max-width:760px'>", unsafe_allow_html=True)
    st.markdown(
        "<div style='font-family:IBM Plex Mono,monospace;font-size:11px;"
        "font-weight:600;letter-spacing:.12em;color:#5a6fcc;margin-bottom:12px;'>"
        "OUTOFCLASS?!  /  STUDENT ACTIVITY FEED</div>",
        unsafe_allow_html=True
    )
    st.title("I'm so bored gng?")
    st.markdown("Find something to do with people around you.")
    st.markdown("</div>", unsafe_allow_html=True)

    if st.button("Surprise me"):
        candidates = [a for a in st.session_state.activities
                      if can_view(a) and (is_active(a) or is_upcoming(a))
                      and user not in a["participants"] and a["creator"] != user]
        st.session_state.suggested_id = random.choice(candidates)["id"] if candidates else None
    if st.session_state.suggested_id:
        pick = next((a for a in st.session_state.activities
                     if a["id"] == st.session_state.suggested_id), None)
        if pick and can_view(pick):
            st.info(f"Try **{pick['name']}** at {pick['location']} · {activity_start(pick).strftime('%H:%M')}")
        else:
            st.caption("No open activities to suggest right now. Start one?")
    elif st.session_state.suggested_id is None and "surprise_clicked" in st.session_state:
        st.caption("No open activities right now. Start one?")

    st.divider()
    st.markdown("### Find your next thing")
    c1, c2, c3 = st.columns([1.2, 1, 1])
    with c1:
        time_filter = st.selectbox("Time", ["Any time", "Happening now", "Next 30 min", "Next hour", "After school"])
    with c2:
        category_filter = st.selectbox("Category", ["All"] + CATEGORIES)
    with c3:
        location_filter = st.selectbox("Location", ["All"] + LOCATIONS)

    now = datetime.now()
    feed = [a for a in st.session_state.activities if can_view(a) and (is_active(a) or is_upcoming(a))]
    if time_filter == "Happening now":
        feed = [a for a in feed if is_active(a)]
    elif time_filter == "Next 30 min":
        feed = [a for a in feed if now <= activity_start(a) <= now + timedelta(minutes=30)]
    elif time_filter == "Next hour":
        feed = [a for a in feed if now <= activity_start(a) <= now + timedelta(hours=1)]
    elif time_filter == "After school":
        feed = [a for a in feed if activity_start(a).hour >= 14]
    if category_filter != "All":
        feed = [a for a in feed if a["category"] == category_filter]
    if location_filter != "All":
        feed = [a for a in feed if a["location"] == location_filter]
    feed.sort(key=activity_start)

    if not feed:
        st.markdown("## Nothing lined up.")
        st.write("The feed is quiet for now. Start something small; someone might be down.")
        if st.button("Create an activity"):
            st.session_state.page = "Create"
            st.rerun()
    else:
        for activity in feed:
            activity_row(activity)

# Create yea obv
elif page == "Create":
    st.markdown("<div style='font-family:IBM Plex Mono,monospace;font-size:11px;font-weight:600;letter-spacing:.12em;color:#5a6fcc;'>OUTOFCLASS?!  /  CREATE</div>", unsafe_allow_html=True)
    st.title("Start something.")
    st.write("Can't find anything? Put a plan out there.")
    st.divider()

    with st.form("create_activity"):
        name = st.text_input("Activity name", max_chars=30, placeholder="Anyone down for badminton?")
        col1, col2 = st.columns(2)
        with col1:
            activity_date = st.date_input("Date", min_value=date.today(), value=date.today())
            location = st.selectbox("Location", LOCATIONS)
            category = st.selectbox("Category", CATEGORIES)
        with col2:
            activity_time = st.time_input("Start time", value=time(15, 45))
            duration = st.selectbox("Duration", [30, 45, 60, 90, 120], format_func=lambda n: f"{n} minutes")
            capacity = st.number_input("Participant limit (0 = no limit)", min_value=0, max_value=100, value=0)
        about = st.text_input("A little more (optional)", max_chars=100)
        visibility = st.radio("Who can see and join?", ["School-wide", "Friends-only", "Invite-only"], horizontal=True)
        submitted = st.form_submit_button("Create activity")

    if submitted:
        errors = []
        if not name.strip():
            errors.append("Add an activity name.")
        if datetime.combine(activity_date, activity_time) < datetime.now():
            errors.append("Choose a future date and time.")
        for error in errors:
            st.error(error)
        if not errors:
            st.session_state.activities.append({
                "id": str(uuid.uuid4()), "name": name.strip(),
                "date": activity_date.isoformat(), "time": activity_time.isoformat(),
                "duration": duration, "about": about.strip(),
                "location": location, "category": category,
                "visibility": visibility, "capacity": int(capacity),
                "creator": user, "participants": []
            })
            st.success("Activity created.")
            st.session_state.page = "Discover"
            st.rerun()

# My activities???
elif page == "My Activities":
    st.markdown("<div style='font-family:IBM Plex Mono,monospace;font-size:11px;font-weight:600;letter-spacing:.12em;color:#5a6fcc;'>OUTOFCLASS?!  /  YOUR PLANS</div>", unsafe_allow_html=True)
    st.title("My Activities")
    joined = [a for a in st.session_state.activities if user in a["participants"]]
    created = [a for a in st.session_state.activities if a["creator"] == user]
    tab_joined, tab_created = st.tabs(["Joined", "Created"])
    with tab_joined:
        if not joined:
            st.write("You haven't joined anything yet.")
        for a in sorted(joined, key=activity_start):
            activity_row(a)
    with tab_created:
        if not created:
            st.write("You haven't put anything out there yet.")
        for a in sorted(created, key=activity_start):
            activity_row(a)

# Profile stuf ig
elif page == "Profile":
    st.markdown("<div style='font-family:IBM Plex Mono,monospace;font-size:11px;font-weight:600;letter-spacing:.12em;color:#5a6fcc;'>OUTOFCLASS?!  /  PROFILE</div>", unsafe_allow_html=True)
    st.title("Make it yours.")
    st.write("Pick a few interests. They're optional, and you can change them anytime.")
    selected = st.multiselect("Interests", INTERESTS, default=st.session_state.user_interests)
    if st.button("Save interests"):
        st.session_state.user_interests = selected
        st.success("Saved.")
    st.divider()
    created_count = sum(a["creator"] == user for a in st.session_state.activities)
    joined_count = sum(user in a["participants"] for a in st.session_state.activities)
    c1, c2 = st.columns([1, 1])
    c1.metric("Created", created_count)
    c2.metric("Joined", joined_count)
    st.caption("Email verification and shared accounts are not implemented in this prototype.")
