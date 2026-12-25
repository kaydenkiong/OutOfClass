import streamlit as st
from datetime import date, datetime, time, timedelta
from uuid import uuid4
import random
import sqlite3
import json
import os
from contextlib import closing, contextmanager
from pathlib import Path
from html import escape
from zoneinfo import ZoneInfo

# ============================================================
# OUTOFCLASS?!
# Kayden was here :D
# ok so design is peak rn we aint changin it further :D
# ============================================================

st.set_page_config(
    page_title="OutOfClass?!",
    page_icon="favicon.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAPER = "#F4F0E6"
PAPER_DARK = "#E8E1D2"
INK = "#211D2B"
MUTED = "#756E79"
COBALT = "#4255FF"
LIME = "#D7FF3F"
ORANGE = "#FF7043"
LINE = "#D6CEBE"

LOCATIONS = ["InfoHub", "Field", "Atrium", "Other"]
CATEGORIES = [
    "Sports", "Board/Card Games", "Study/Homework",
    "Creative", "Chill", "Other",
]
INTERESTS = [
    "Badminton", "Basketball", "Chess", "Games", "Gym", "Music",
    "Drawing", "Study", "Running", "Volleyball", "Coding", "Chill",
]
DURATIONS = [15, 30, 45, 60, 90, 120]
SG_TZ = ZoneInfo("Asia/Singapore")
DB_PATH = os.environ.get("OUTOFCLASS_DB_PATH", "outofclass.db")

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

    :root {{
      --paper: {PAPER}; --paper-dark: {PAPER_DARK}; --ink: {INK};
      --muted: {MUTED}; --cobalt: {COBALT}; --lime: {LIME};
      --orange: {ORANGE}; --line: {LINE};
    }}

    div[data-testid="stTabs"] button {{
        background-color: #E8E1D2 !important;
        color: #756E79 !important;
    }}

    div[data-testid="stTabs"] button[aria-selected="true"] {{
        background-color: #D6D0C4 !important;
        color: #211D2B !important;
    }}

    .stApp {{ background: var(--paper); color: var(--ink); }}
    .block-container {{ max-width: 1180px; padding-top: 2rem; padding-bottom: 4rem; }}
    h1,h2,h3,h4 {{ font-family:'Space Grotesk',sans-serif !important; color:var(--ink) !important; }}
    h1 {{ letter-spacing:-.075em !important; line-height:.98 !important; font-weight:700 !important; }}
    h2 {{ letter-spacing:-.055em !important; font-weight:700 !important; }}
    h3 {{ letter-spacing:-.04em !important; font-weight:600 !important; }}
    p, label, [data-testid="stMarkdownContainer"] {{ font-family:'Space Grotesk',sans-serif; }}
    [data-testid="stCaptionContainer"] p, .stCaption {{
      font-family:'IBM Plex Mono',monospace !important; color:var(--muted) !important;
      font-size:.72rem !important; letter-spacing:.025em;
    }}
    section[data-testid="stSidebar"] {{ background:var(--paper-dark); border:0; }}
    section[data-testid="stSidebar"] .block-container {{ padding-top:1.4rem; }}
    section[data-testid="stSidebar"] h2 {{ letter-spacing:-.07em !important; }}
    .brand-kicker {{
      font-family:'IBM Plex Mono',monospace; font-size:.68rem; font-weight:600;
      letter-spacing:.14em; color:var(--cobalt); text-transform:uppercase;
      margin-bottom:.6rem;
    }}
    .hero {{
      background:var(--ink); color:white; padding:1.5rem 1.6rem;
      border-radius:4px; position:relative; overflow:hidden; margin-bottom:1.2rem;
    }}
    .hero h1 {{ color:white !important; margin:0; }}
    .hero p {{ color:#E5E1EA !important; margin:.65rem 0 0 0; }}
    .hero-mark {{
      position:absolute; right:1.3rem; top:.45rem; color:var(--lime);
      font-family:'Space Grotesk',sans-serif; font-size:5rem; font-weight:700;
      letter-spacing:-.1em; line-height:1; transform:rotate(-8deg);
    }}
    .section-kicker {{
      font-family:'IBM Plex Mono',monospace; font-size:.68rem; letter-spacing:.1em;
      text-transform:uppercase; color:var(--muted); margin-bottom:.25rem;
    }}
    .activity-name {{ font-size:1.45rem; font-weight:700; letter-spacing:-.055em; line-height:1.1; }}
    .activity-meta {{ color:var(--muted); font-size:.88rem; }}
    .pill {{
      display:inline-block; font-family:'IBM Plex Mono',monospace; font-size:.65rem;
      letter-spacing:.04em; text-transform:uppercase; padding:.25rem .45rem;
      background:var(--lime); color:var(--ink); border-radius:2px; font-weight:600;
    }}
    .pill-blue {{ background:var(--cobalt); color:white; }}
    .pill-orange {{ background:var(--orange); color:var(--ink); }}
    .empty-state {{
      padding:1.4rem 0; border-top:1px solid var(--line); border-bottom:1px solid var(--line);
    }}
    .stButton > button, .stFormSubmitButton > button {{
      border-radius:3px !important; border:1.5px solid var(--ink) !important;
      background:var(--ink) !important; color:white !important;
      padding:.58rem .95rem; font-family:'Space Grotesk',sans-serif !important;
      font-weight:600 !important; box-shadow:none !important;
      transition:transform .12s ease, background .12s ease;
    }}
    .stButton > button:hover, .stFormSubmitButton > button:hover {{
      background:var(--cobalt) !important; border-color:var(--cobalt) !important;
      color:white !important; transform:translateY(-1px);
    }}
    .stButton > button[kind="secondary"] {{
      background:transparent !important; color:var(--ink) !important;
    }}
    div[data-testid="stVerticalBlockBorderWrapper"] {{ border:0 !important; box-shadow:none !important; }}
    div[data-testid="stMetric"] {{ background:transparent; border:0; padding:0; }}
    div[data-testid="stMetric"] label {{ color:var(--muted) !important; }}
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {{
      font-family:'Space Grotesk',sans-serif; letter-spacing:-.06em; color:var(--ink);
    }}
    .stTextInput input, .stSelectbox div[data-baseweb="select"],
    .stDateInput input, .stTimeInput input, .stNumberInput input,
    .stMultiSelect div[data-baseweb="select"], .stTextArea textarea {{
      border-radius:3px !important; background:white !important; color:var(--ink) !important;
    }}
    .stTextInput label, .stSelectbox label, .stDateInput label,
    .stTimeInput label, .stNumberInput label, .stRadio label,
    .stMultiSelect label, .stTextArea label {{
      color:var(--ink) !important; font-weight:600 !important;
    }}
    hr {{ border-color:var(--line) !important; }}
    [data-testid="stAlert"] {{ border:0; border-radius:3px; }}
    [data-testid="stProgressBar"] > div > div {{ background:var(--cobalt) !important; }}
    div[data-testid="stTabs"] button {{ font-family:'Space Grotesk',sans-serif; }}
    </style>
    """,
    unsafe_allow_html=True,
)


def db_connect():
    return sqlite3.connect(DB_PATH, timeout=10)


@contextmanager
def db_transaction():
    # Acquire the write lock before reading so concurrent changes cannot overwrite each other.
    with closing(db_connect()) as conn:
        with conn:
            conn.execute("BEGIN IMMEDIATE")
            yield conn


def init_db():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    with db_transaction() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS activities (
                id TEXT PRIMARY KEY,
                data TEXT NOT NULL
            )
            """
        )


def load_activities():
    with closing(db_connect()) as conn:
        rows = conn.execute("SELECT data FROM activities").fetchall()
    return [json.loads(row[0]) for row in rows]


def save_activity(activity):
    # New records only. Existing records are changed using update_activity().
    with db_transaction() as conn:
        conn.execute(
            "INSERT INTO activities (id, data) VALUES (?, ?)",
            (activity["id"], json.dumps(activity)),
        )


def update_activity(activity_id, change):
    with db_transaction() as conn:
        row = conn.execute(
            "SELECT data FROM activities WHERE id = ?", (activity_id,)
        ).fetchone()
        if row is None:
            return "This activity is no longer available :("
        activity = json.loads(row[0])
        changed, message = change(activity)
        if changed:
            conn.execute(
                "UPDATE activities SET data = ? WHERE id = ?",
                (json.dumps(activity), activity_id),
            )
        return message


def delete_activity(activity_id):
    with db_transaction() as conn:
        conn.execute("DELETE FROM activities WHERE id = ?", (activity_id,))


try:
    init_db()
    # Reload on every Streamlit rerun, not just at session creation.
    st.session_state.activities = load_activities()
except (sqlite3.Error, OSError, ValueError):
    st.error("Couldn't load activities rn. Try refreshing in a bit.")
    st.stop()


defaults = {
    "user_name": "Student",
    "user_interests": [],
    "page": "Discover",
    "suggested_id": None,
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

user = st.session_state.user_name.strip() or "Student"


def start_dt(activity):
    return datetime.combine(
        date.fromisoformat(activity["date"]),
        time.fromisoformat(activity["time"]),
        tzinfo=SG_TZ,
    )


def end_dt(activity):
    return start_dt(activity) + timedelta(minutes=int(activity["duration"]))


def status_of(activity):
    if activity.get("status") == "cancelled":
        return "CANCELLED"
    now = datetime.now(SG_TZ)
    if start_dt(activity) <= now <= end_dt(activity):
        return "HAPPENING NOW"
    if start_dt(activity) > now:
        return "UPCOMING"
    return "ENDED"


def is_discoverable(activity):
    return status_of(activity) in {"UPCOMING", "HAPPENING NOW"}


def can_view(activity, viewer=None):
    viewer = viewer or user
    visibility = activity.get("visibility", "School-wide")
    return visibility == "School-wide" or viewer == activity["creator"] or viewer in activity["participants"]


def visible_activities():
    return [a for a in st.session_state.activities if can_view(a)]


def move_to(page):
    st.session_state.pending_page = page
    st.rerun()


def apply_activity_change(activity_id, change):
    try:
        return update_activity(activity_id, change)
    except (sqlite3.Error, OSError, ValueError):
        return "Couldn't save that change rn. Try again."


def join_activity(activity):
    def change(current):
        if user == current["creator"]:
            return False, "YOU created this activity."
        if user in current["participants"]:
            return False, "You're already in lol."
        if not can_view(current):
            return False, "This activity isn't available to you."
        if not is_discoverable(current):
            return False, "This activity is no longer open :("
        cap = int(current.get("capacity", 0))
        if cap and len(current["participants"]) >= cap:
            return False, "This activity is full :("
        current["participants"].append(user)
        return True, "You're in. See you there!"

    return apply_activity_change(activity["id"], change)


def leave_activity(activity):
    def change(current):
        if current.get("status") == "cancelled":
            return False, "This activity has been cancelled."
        if user not in current["participants"]:
            return False, "You're not in this activity."
        current["participants"].remove(user)
        return True, "You've left the activity."

    return apply_activity_change(activity["id"], change)


def cancel_activity(activity):
    def change(current):
        if user != current["creator"]:
            return False, "Only the host can cancel this activity."
        if current.get("status") == "cancelled":
            return False, "This activity is already cancelled."
        current["status"] = "cancelled"
        return True, "Activity cancelled."

    return apply_activity_change(activity["id"], change)


def render_activity(activity, show_manage=False, compact=False):
    """Render a clean activity row and its available actions."""
    status = status_of(activity)
    owner = user == activity["creator"]
    joined = user in activity["participants"]
    count = len(activity["participants"])
    capacity = int(activity.get("capacity", 0))
    full = bool(capacity and count >= capacity)

    left, right = st.columns([5, 1.15], vertical_alignment="center")
    with left:
        tag_class = "pill"
        if status == "HAPPENING NOW":
            tag_class = "pill-orange"
        elif status == "CANCELLED":
            tag_class = "pill-blue"
        st.markdown(
            f'<span class="{tag_class}">{status}</span> '
            f'<span class="section-kicker">{activity["category"].upper()}</span>',
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="activity-name">{escape(str(activity["name"]))}</div>', unsafe_allow_html=True)
        when = start_dt(activity).strftime("%a, %d %b · %H:%M")
        st.markdown(
            f'<div class="activity-meta">{when} · {activity["duration"]} min · {activity["location"]}</div>',
            unsafe_allow_html=True,
        )
        st.caption(
            f"Hosted by {activity['creator']} · {count} joined"
            + (f" / {capacity} max" if capacity else " · no limit")
        )
        if activity.get("about") and not compact:
            st.write(activity["about"])

    with right:
        if owner:
            st.caption("YOUR ACTIVITY")
            if show_manage and status != "CANCELLED":
                if st.button("Cancel", key=f"cancel_{activity['id']}", type="secondary"):
                    st.session_state.activity_message = cancel_activity(activity)
                    st.session_state.suggested_id = None
                    st.rerun()
        elif joined:
            if status != "CANCELLED" and st.button("Leave", key=f"leave_{activity['id']}", type="secondary"):
                st.session_state.activity_message = leave_activity(activity)
                st.rerun()
            else:
                st.caption("JOINED")
        elif status in {"UPCOMING", "HAPPENING NOW"}:
            if full:
                st.caption("FULL")
            elif st.button("Join", key=f"join_{activity['id']}"):
                st.session_state.activity_message = join_activity(activity)
                st.rerun()
        else:
            st.caption("CLOSED")
    st.divider()


def page_header(kicker, title, subtitle):
    st.markdown(f'<div class="brand-kicker">OUTOFCLASS?! / {kicker}</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(subtitle)

if "pending_page" in st.session_state:
    st.session_state.page = st.session_state.pop("pending_page")
    
with st.sidebar:
    st.markdown("## OutOfClass?!")
    st.caption("yep a lil' less ded time.")
    st.divider()

    updated_name = st.text_input(
        "Display name",
        value=st.session_state.user_name,
        max_chars=24,
        key="display_name_input",
    )
    if updated_name.strip():
        st.session_state.user_name = updated_name.strip()
        user = updated_name.strip()

    st.radio(
        "Navigate",
        ["Discover", "Create", "My Activities", "Profile"],
        key="page",
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("Find smth to do with people around you :D")
    st.markdown(
        f'<div style="font-family:IBM Plex Mono,monospace;font-size:.65rem;'
        f'color:{MUTED};letter-spacing:.08em;">student-driven · SST</div>',
        unsafe_allow_html=True,
    )

page = st.session_state.page
if "activity_message" in st.session_state:
    st.toast(st.session_state.pop("activity_message"))

if page == "Discover":
    if "saved_message" in st.session_state:
        st.success(st.session_state.pop("saved_message"))
        
    st.markdown(
        f"""
        <div class="hero">
          <div class="hero-mark">?!</div>
          <div class="brand-kicker" style="color:{LIME};">student activity feed / SST</div>
          <h1>Yoo {escape(user)}, ya boreddd gng??<br>Wats da move?</h1>
          <p>Find something to do with ppl around ya.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    top_a, top_b = st.columns([4, 1], vertical_alignment="center")
    with top_a:
        st.markdown("### Find ur next thing")
    with top_b:
        if st.button("Surprise me", use_container_width=True):
            options = [
                a for a in visible_activities()
                if is_discoverable(a)
                and user not in a["participants"]
                and a["creator"] != user
                and not (a.get("capacity") and len(a["participants"]) >= a["capacity"])
            ]
            interests = set(st.session_state.user_interests)
            category_interest_map = {
                "Sports": {"Badminton", "Basketball", "Gym", "Running", "Volleyball"},
                "Board/Card Games": {"Chess", "Games"},
                "Study/Homework": {"Study", "Coding"},
                "Creative": {"Music", "Drawing", "Coding"},
                "Chill": {"Chill"},
            }
            matching = [
                a for a in options
                if interests.intersection(category_interest_map.get(a["category"], set()))
            ]
            pool = matching or options
            st.session_state.suggested_id = random.choice(pool)["id"] if pool else "NONE"
            st.rerun()

    suggested_id = st.session_state.suggested_id
    if suggested_id:
        if suggested_id == "NONE":
            st.info("No open activities to suggest right now. Wanna start smth?")
        else:
            picked = next((a for a in st.session_state.activities if a["id"] == suggested_id), None)
            if (picked and can_view(picked) and is_discoverable(picked)
                    and picked["creator"] != user and user not in picked["participants"]
                    and (not int(picked.get("capacity", 0))
                         or len(picked["participants"]) < int(picked["capacity"]))):
                st.markdown(
                    f'<div style="background:{LIME};padding:.8rem 1rem;border-radius:3px;'
                    f'color:{INK};font-weight:600;">TRY THIS → {escape(str(picked["name"]))} · '
                    f'{picked["location"]} · {start_dt(picked).strftime("%H:%M")}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.caption("That suggestion is no longer available. Try again.")

    st.divider()
    f1, f2, f3, f4 = st.columns([1.2, 1, 1, 1.2])
    with f1:
        time_filter = st.selectbox(
            "When", ["Any time", "Happening now", "Next 30 min", "Next hour", "After school"]
        )
    with f2:
        category_filter = st.selectbox("Category", ["All"] + CATEGORIES)
    with f3:
        location_filter = st.selectbox("Location", ["All"] + LOCATIONS)
    with f4:
        sort_filter = st.selectbox("Sort", ["Soonest", "Recently created", "Most spaces"])

    now = datetime.now(SG_TZ)
    feed = [a for a in visible_activities() if is_discoverable(a)]

    if time_filter == "Happening now":
        feed = [a for a in feed if status_of(a) == "HAPPENING NOW"]
    elif time_filter == "Next 30 min":
        feed = [a for a in feed if status_of(a) == "HAPPENING NOW" or now <= start_dt(a) <= now + timedelta(minutes=30)]
    elif time_filter == "Next hour":
        feed = [a for a in feed if status_of(a) == "HAPPENING NOW" or now <= start_dt(a) <= now + timedelta(hours=1)]
    elif time_filter == "After school":
        feed = [a for a in feed if start_dt(a).hour >= 14]

    if category_filter != "All":
        feed = [a for a in feed if a["category"] == category_filter]
    if location_filter != "All":
        feed = [a for a in feed if a["location"] == location_filter]

    if sort_filter == "Soonest":
        feed.sort(key=start_dt)
    elif sort_filter == "Recently created":
        feed.sort(key=lambda a: a.get("created_at", ""), reverse=True)
    else:
        feed.sort(
            key=lambda a: (
                float("inf") if not int(a.get("capacity", 0))
                else int(a.get("capacity", 0)) - len(a["participants"])
            ),
            reverse=True,
        )

    st.caption(f"{len(feed)} activit{'y' if len(feed) == 1 else 'ies'} found{' :C' if len(feed) == 0 else ''}")
    if not feed:
        st.markdown(
            '<div class="empty-state"><h3>Yea nun lined up lwk...</h3>'
            '<p>The feed is quiet. Start a small somethin; sum1 might be down yk.</p></div>',
            unsafe_allow_html=True,
        )
        if st.button("Create an activity"):
            move_to("Create")
    else:
        for activity in feed:
            render_activity(activity)

elif page == "Create":
    page_header("CREATE", "Start something.", "Can't find anything? Put a plan out there.")
    st.markdown(
        f'<div style="background:{COBALT};color:white;padding:.7rem 1rem;border-radius:3px;'
        f'font-family:IBM Plex Mono,monospace;font-size:.7rem;letter-spacing:.06em;">'
        f'shld take u under 30 secs gng :D.</div>',
        unsafe_allow_html=True,
    )
    st.write("")

    now = datetime.now(SG_TZ)
    default_start = now + timedelta(hours=1)
    minutes = (default_start.minute + 14) // 15 * 15
    default_start = default_start.replace(minute=0, second=0, microsecond=0) + timedelta(minutes=minutes)

    with st.form("create_activity_form", clear_on_submit=True):
        activity_name = st.text_input(
            "Add activity name",
            max_chars=40,
            placeholder="Anyone down for badminton?",
        )

        col1, col2 = st.columns(2)
        with col1:
            activity_date = st.date_input("Date", min_value=now.date(), value=default_start.date())
            location = st.selectbox("Location", LOCATIONS)
            category = st.selectbox("Category", CATEGORIES)
        with col2:
            activity_time = st.time_input(
                "Start time",
                value=default_start.time().replace(tzinfo=None),
                step=900,
            )
            duration = st.selectbox(
                "Duration",
                DURATIONS,
                index=1,
                format_func=lambda minutes: f"{minutes} minutes",
            )
            capacity = st.number_input(
                "Participant limit (0 = no limit)",
                min_value=0,
                max_value=100,
                value=0,
                step=1,
            )

        about = st.text_input("A lil' more maybe? (optional)", max_chars=120, placeholder="Bring ya own racket.")
        visibility = st.radio(
            "Who can see and join?",
            ["School-wide", "Friends-only", "Invite-only"],
            horizontal=True,
        )
        submitted = st.form_submit_button("Create activity fr", use_container_width=True)

    if submitted:
        errors = []
        proposed_start = datetime.combine(activity_date, activity_time, tzinfo=SG_TZ)
        if not activity_name.strip():
            errors.append("Add an activity name.")
        if proposed_start <= datetime.now(SG_TZ):
            errors.append("Choose a future date and time.")
        if int(capacity) < 0:
            errors.append("Nuh uh no negatives here.")

        if errors:
            for error in errors:
                st.error(error)
        else:
            new_activity = {
                "id": str(uuid4()),
                "name": activity_name.strip(),
                "date": activity_date.isoformat(),
                "time": activity_time.isoformat(),
                "duration": int(duration),
                "about": about.strip(),
                "location": location,
                "category": category,
                "visibility": visibility,
                "capacity": int(capacity),
                "creator": user,
                "participants": [],
                "status": "open",
                "created_at": datetime.now(SG_TZ).isoformat(timespec="seconds"),
            }
            try:
                save_activity(new_activity)
            except (sqlite3.Error, OSError, ValueError):
                st.error("Couldn't save ur activity rn. Try again.")
            else:
                st.session_state.suggested_id = None
                st.session_state.pending_page = "Discover"
                st.session_state.saved_message = "Saved!! Ur activity is live :D"
                st.rerun()

elif page == "My Activities":
    page_header("YOUR PLANS", "My Activities", "Ur plans, all in one place. Is ts tuff?")
    created = [a for a in st.session_state.activities if a["creator"] == user]
    joined = [a for a in st.session_state.activities if user in a["participants"]]

    total_col, joined_col, created_col = st.columns(3)
    total_col.metric("Total plans", len(set(a["id"] for a in created + joined)))
    joined_col.metric("Joined", len(joined))
    created_col.metric("Created", len(created))
    st.divider()

    tab_joined, tab_created = st.tabs(["Joined", "Created"])
    with tab_joined:
        if not joined:
            st.markdown('<div class="empty-state"><h3>Urm no plans yet.</h3><p>Find one and hop on.</p></div>', unsafe_allow_html=True)
            if st.button("Explore activities", key="explore_joined"):
                move_to("Discover")
        else:
            for activity in sorted(joined, key=start_dt):
                render_activity(activity, show_manage=False)

    with tab_created:
        if not created:
            st.markdown("<div class=\"empty-state\"><h3>You haven't hosted anything.</h3><p>Start something for ur ppl.</p></div>", unsafe_allow_html=True)
            if st.button("Create ur first activity", key="create_first"):
                move_to("Create")
        else:
            for activity in sorted(created, key=start_dt):
                render_activity(activity, show_manage=True)

elif page == "Profile":
    page_header("PROFILE", "Make it urs.", "Choose what you're into. Recommendations can use these stuff.")
    selected = st.multiselect(
        "Ya interests",
        INTERESTS,
        default=st.session_state.user_interests,
    )
    if st.button("Save interests"):
        st.session_state.user_interests = selected
        st.success("Saved.")

    st.divider()
    created_count = sum(a["creator"] == user for a in st.session_state.activities)
    joined_count = sum(user in a["participants"] for a in st.session_state.activities)
    c1, c2 = st.columns(2)
    c1.metric("Activities created", created_count)
    c2.metric("Activities joined", joined_count)

    st.markdown("### Your interests")
    if selected:
        st.write(" · ".join(selected))
    else:
        st.caption("Welp no interests selected yet.")

    st.divider()
    st.caption(
        "Prototype tho: activities are stored in a local SQLite database. On Render, attach a persistent disk to keep data across deploys/restarts. "
        "User authentication, a friends list, invite lists, and email verification are not implemented yet."
    )
