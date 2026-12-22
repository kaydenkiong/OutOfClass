import streamlit as st
from datetime import date, datetime, time, timedelta
from uuid import uuid4
import random

# ============================================================
# outofclass?!
# kayden was here :D
# ============================================================

st.set_page_config(
    page_title="outofclass?!",
    page_icon="favicon.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

paper = "#F4F0E6"
paper_dark = "#E8E1D2"
ink = "#211D2B"
muted = "#756E79"
cobalt = "#4255FF"
lime = "#D7FF3F"
orange = "#FF7043"
line = "#D6CEBE"

locations = ["infohub", "field", "atrium", "other"]
categories = [
    "sports", "board/card games", "study/homework",
    "creative", "chill", "other",
]
interests = [
    "badminton", "basketball", "chess", "games", "gym", "music",
    "drawing", "study", "running", "volleyball", "coding", "chill",
]
durations = [15, 30, 45, 60, 90, 120]

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=space+grotesk:wght@400;500;600;700&family=ibm+plex+mono:wght@400;500;600&display=swap');

    :root {{
      --paper: {paper}; --paper-dark: {paper_dark}; --ink: {ink};
      --muted: {muted}; --cobalt: {cobalt}; --lime: {lime};
      --orange: {orange}; --line: {line};
    }}
    .stapp {{ background: var(--paper); color: var(--ink); }}
    .block-container {{ max-width: 1180px; padding-top: 2rem; padding-bottom: 4rem; }}
    h1,h2,h3,h4 {{ font-family:'space grotesk',sans-serif !important; color:var(--ink) !important; }}
    h1 {{ letter-spacing:-.075em !important; line-height:.98 !important; font-weight:700 !important; }}
    h2 {{ letter-spacing:-.055em !important; font-weight:700 !important; }}
    h3 {{ letter-spacing:-.04em !important; font-weight:600 !important; }}
    p, label, [data-testid="stmarkdowncontainer"] {{ font-family:'space grotesk',sans-serif; }}
    [data-testid="stcaptioncontainer"] p, .stcaption {{
      font-family:'ibm plex mono',monospace !important; color:var(--muted) !important;
      font-size:.72rem !important; letter-spacing:.025em;
    }}
    section[data-testid="stsidebar"] {{ background:var(--paper-dark); border:0; }}
    section[data-testid="stsidebar"] .block-container {{ padding-top:1.4rem; }}
    section[data-testid="stsidebar"] h2 {{ letter-spacing:-.07em !important; }}
    .brand-kicker {{
      font-family:'ibm plex mono',monospace; font-size:.68rem; font-weight:600;
      letter-spacing:.14em; color:var(--cobalt); text-transform:uppercase;
      margin-bottom:.6rem;
    }}
    .hero {{
      background:var(--ink); color:white; padding:1.5rem 1.6rem;
      border-radius:4px; position:relative; overflow:hidden; margin-bottom:1.2rem;
    }}
    .hero h1 {{ color:white !important; margin:0; }}
    .hero p {{ color:#e5e1ea !important; margin:.65rem 0 0 0; }}
    .hero-mark {{
      position:absolute; right:1.3rem; top:.45rem; color:var(--lime);
      font-family:'space grotesk',sans-serif; font-size:5rem; font-weight:700;
      letter-spacing:-.1em; line-height:1; transform:rotate(-8deg);
    }}
    .section-kicker {{
      font-family:'ibm plex mono',monospace; font-size:.68rem; letter-spacing:.1em;
      text-transform:uppercase; color:var(--muted); margin-bottom:.25rem;
    }}
    .activity-name {{ font-size:1.45rem; font-weight:700; letter-spacing:-.055em; line-height:1.1; }}
    .activity-meta {{ color:var(--muted); font-size:.88rem; }}
    .pill {{
      display:inline-block; font-family:'ibm plex mono',monospace; font-size:.65rem;
      letter-spacing:.04em; text-transform:uppercase; padding:.25rem .45rem;
      background:var(--lime); color:var(--ink); border-radius:2px; font-weight:600;
    }}
    .pill-blue {{ background:var(--cobalt); color:white; }}
    .pill-orange {{ background:var(--orange); color:var(--ink); }}
    .empty-state {{
      padding:1.4rem 0; border-top:1px solid var(--line); border-bottom:1px solid var(--line);
    }}
    .stbutton > button, .stformsubmitbutton > button {{
      border-radius:3px !important; border:1.5px solid var(--ink) !important;
      background:var(--ink) !important; color:white !important;
      padding:.58rem .95rem; font-family:'space grotesk',sans-serif !important;
      font-weight:600 !important; box-shadow:None !important;
      transition:transform .12s ease, background .12s ease;
    }}
    .stbutton > button:hover, .stformsubmitbutton > button:hover {{
      background:var(--cobalt) !important; border-color:var(--cobalt) !important;
      color:white !important; transform:translatey(-1px);
    }}
    .stbutton > button[kind="secondary"] {{
      background:transparent !important; color:var(--ink) !important;
    }}
    div[data-testid="stverticalblockborderwrapper"] {{ border:0 !important; box-shadow:None !important; }}
    div[data-testid="stmetric"] {{ background:transparent; border:0; padding:0; }}
    div[data-testid="stmetric"] label {{ color:var(--muted) !important; }}
    div[data-testid="stmetric"] [data-testid="stmetricvalue"] {{
      font-family:'space grotesk',sans-serif; letter-spacing:-.06em; color:var(--ink);
    }}
    .sttextinput input, .stselectbox div[data-baseweb="select"],
    .stdateinput input, .sttimeinput input, .stnumberinput input,
    .stmultiselect div[data-baseweb="select"], .sttextarea textarea {{
      border-radius:3px !important; background:white !important; color:var(--ink) !important;
    }}
    .sttextinput label, .stselectbox label, .stdateinput label,
    .sttimeinput label, .stnumberinput label, .stradio label,
    .stmultiselect label, .sttextarea label {{
      color:var(--ink) !important; font-weight:600 !important;
    }}
    hr {{ border-color:var(--line) !important; }}
    [data-testid="stalert"] {{ border:0; border-radius:3px; }}
    [data-testid="stprogressbar"] > div > div {{ background:var(--cobalt) !important; }}
    div[data-testid="sttabs"] button {{ font-family:'space grotesk',sans-serif; }}
    </style>
    """,
    unsafe_allow_html=True,
)

defaults = {
    "activities": [],
    "user_name": "student",
    "user_interests": [],
    "page": "discover",
    "suggested_id": None,
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

user = st.session_state.user_name.strip() or "student"


def start_dt(activity):
    return datetime.combine(
        date.fromisoformat(activity["date"]),
        time.fromisoformat(activity["time"]),
    )


def end_dt(activity):
    return start_dt(activity) + timedelta(minutes=int(activity["duration"]))


def status_of(activity):
    if activity.get("status") == "cancelled":
        return "cancelled"
    now = datetime.now()
    if start_dt(activity) <= now <= end_dt(activity):
        return "happening now"
    if start_dt(activity) > now:
        return "upcoming"
    return "ended"


def is_discoverable(activity):
    return status_of(activity) in {"upcoming", "happening now"}


def can_view(activity, viewer=None):
    viewer = viewer or user
    visibility = activity.get("visibility", "school-wide")
    return visibility == "school-wide" or viewer == activity["creator"] or viewer in activity["participants"]


def visible_activities():
    return [a for a in st.session_state.activities if can_view(a)]


def move_to(page):
    st.session_state.page = page
    st.rerun()


def join_activity(activity):
    if user == activity["creator"]:
        return "you created this activity."
    if user in activity["participants"]:
        return "you're already in lol."
    cap = int(activity.get("capacity", 0))
    if cap and len(activity["participants"]) >= cap:
        return "this activity is full :("
    if not is_discoverable(activity):
        return "this activity is no longer open :("
    activity["participants"].append(user)
    return "you're in. see you there!"


def leave_activity(activity):
    if user in activity["participants"]:
        activity["participants"].remove(user)


def render_activity(activity, show_manage=False, compact=False):
    """render a clean activity row and its available actions."""
    status = status_of(activity)
    owner = user == activity["creator"]
    joined = user in activity["participants"]
    count = len(activity["participants"])
    capacity = int(activity.get("capacity", 0))
    full = bool(capacity and count >= capacity)

    left, right = st.columns([5, 1.15], vertical_alignment="center")
    with left:
        tag_class = "pill"
        if status == "happening now":
            tag_class = "pill-orange"
        elif status == "cancelled":
            tag_class = "pill-blue"
        st.markdown(
            f'<span class="{tag_class}">{status}</span> '
            f'<span class="section-kicker">{activity["category"].upper()}</span>',
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="activity-name">{activity["name"]}</div>', unsafe_allow_html=True)
        when = start_dt(activity).strftime("%a, %d %b · %h:%m")
        st.markdown(
            f'<div class="activity-meta">{when} · {activity["duration"]} min · {activity["location"]}</div>',
            unsafe_allow_html=True,
        )
        st.caption(
            f"hosted by {activity['creator']} · {count} joined"
            + (f" / {capacity} max" if capacity else " · no limit")
        )
        if activity.get("about") and not compact:
            st.write(activity["about"])

    with right:
        if owner:
            st.caption("your activity")
            if show_manage and status != "cancelled":
                if st.button("cancel", key=f"cancel_{activity['id']}", type="secondary"):
                    activity["status"] = "cancelled"
                    st.session_state.suggested_id = None
                    st.rerun()
        elif joined:
            if status != "cancelled" and st.button("leave", key=f"leave_{activity['id']}", type="secondary"):
                leave_activity(activity)
                st.rerun()
            else:
                st.caption("joined")
        elif status in {"upcoming", "happening now"}:
            if full:
                st.caption("full")
            elif st.button("join", key=f"join_{activity['id']}"):
                message = join_activity(activity)
                st.toast(message)
                st.rerun()
        else:
            st.caption("closed")
    st.divider()


def page_header(kicker, title, subtitle):
    st.markdown(f'<div class="brand-kicker">outofclass?! / {kicker}</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(subtitle)

if "pending_page" in st.session_state:
    st.session_state.page = st.session_state.pop("pending_page")
    
with st.sidebar:
    st.markdown("## outofclass?!")
    st.caption("yep a lil' less ded time.")
    st.divider()

    updated_name = st.text_input(
        "display name",
        value=st.session_state.user_name,
        max_chars=24,
        key="display_name_input",
    )
    if updated_name.strip():
        st.session_state.user_name = updated_name.strip()
        user = updated_name.strip()

    st.radio(
        "navigate",
        ["discover", "create", "my activities", "profile"],
        key="page",
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("find smth to do with people around you :d")
    st.markdown(
        f'<div style="font-family:ibm plex mono,monospace;font-size:.65rem;'
        f'color:{muted};letter-spacing:.08em;">student-driven · sst</div>',
        unsafe_allow_html=True,
    )

page = st.session_state.page

if page == "discover":
    if "saved_message" in st.session_state:
        st.success(st.session_state.pop("saved_message"))
        
    st.markdown(
        f"""
        <div class="hero">
          <div class="hero-mark">?!</div>
          <div class="brand-kicker" style="color:{lime};">student activity feed / sst</div>
          <h1>yoo {user}, ya boreddd gng??<br>wats da move?</h1>
          <p>find something to do with ppl around ya.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    top_a, top_b = st.columns([4, 1], vertical_alignment="center")
    with top_a:
        st.markdown("### find ur next thing")
    with top_b:
        if st.button("surprise me", use_container_width=True):
            options = [
                a for a in visible_activities()
                if is_discoverable(a)
                and user not in a["participants"]
                and a["creator"] != user
                and not (a.get("capacity") and len(a["participants"]) >= a["capacity"])
            ]
            st.session_state.suggested_id = random.choice(options)["id"] if options else "None"
            st.rerun()

    suggested_id = st.session_state.suggested_id
    if suggested_id:
        if suggested_id == "None":
            st.info("no open activities to suggest right now. wanna start smth?")
        else:
            picked = next((a for a in st.session_state.activities if a["id"] == suggested_id), None)
            if picked and can_view(picked) and is_discoverable(picked):
                st.markdown(
                    f'<div style="background:{lime};padding:.8rem 1rem;border-radius:3px;'
                    f'color:{ink};font-weight:600;">try this → {picked["name"]} · '
                    f'{picked["location"]} · {start_dt(picked).strftime("%h:%m")}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.caption("that suggestion is no longer available. try again.")

    st.divider()
    f1, f2, f3, f4 = st.columns([1.2, 1, 1, 1.2])
    with f1:
        time_filter = st.selectbox(
            "when", ["any time", "happening now", "next 30 min", "next hour", "after school"]
        )
    with f2:
        category_filter = st.selectbox("category", ["all"] + categories)
    with f3:
        location_filter = st.selectbox("location", ["all"] + locations)
    with f4:
        sort_filter = st.selectbox("sort", ["soonest", "recently created", "most spaces"])

    now = datetime.now()
    feed = [a for a in visible_activities() if is_discoverable(a)]

    if time_filter == "happening now":
        feed = [a for a in feed if status_of(a) == "happening now"]
    elif time_filter == "next 30 min":
        feed = [a for a in feed if now <= start_dt(a) <= now + timedelta(minutes=30)]
    elif time_filter == "next hour":
        feed = [a for a in feed if now <= start_dt(a) <= now + timedelta(hours=1)]
    elif time_filter == "after school":
        feed = [a for a in feed if start_dt(a).hour >= 14]

    if category_filter != "all":
        feed = [a for a in feed if a["category"] == category_filter]
    if location_filter != "all":
        feed = [a for a in feed if a["location"] == location_filter]

    if sort_filter == "soonest":
        feed.sort(key=start_dt)
    elif sort_filter == "recently created":
        feed.sort(key=lambda a: a.get("created_at", ""), reverse=True)
    else:
        feed.sort(
            key=lambda a: (int(a.get("capacity", 0)) - len(a["participants"]))
            if int(a.get("capacity", 0)) else 9999,
            reverse=True,
        )

    st.caption(f"{len(feed)} activit{'y' if len(feed) == 1 else 'ies'} found{' :c' if len(feed) == 0 else ''}")
    if not feed:
        st.markdown(
            '<div class="empty-state"><h3>yea nun lined up lwk...</h3>'
            '<p>the feed is quiet. start a small somethin; sum1 might be down yk.</p></div>',
            unsafe_allow_html=True,
        )
        if st.button("create an activity"):
            move_to("create")
    else:
        for activity in feed:
            render_activity(activity)

elif page == "create":
    page_header("create", "start something.", "can't find anything? put a plan out there.")
    st.markdown(
        f'<div style="background:{cobalt};color:white;padding:.7rem 1rem;border-radius:3px;'
        f'font-family:ibm plex mono,monospace;font-size:.7rem;letter-spacing:.06em;">'
        f'shld take u under 30 secs gng :d.</div>',
        unsafe_allow_html=True,
    )
    st.write("")

    with st.form("create_activity_form", clear_on_submit=True):
        activity_name = st.text_input(
            "add activity name",
            max_chars=40,
            placeholder="anyone down for badminton?",
        )

        col1, col2 = st.columns(2)
        with col1:
            activity_date = st.date_input("date", min_value=date.today(), value=date.today())
            location = st.selectbox("location", locations)
            category = st.selectbox("category", categories)
        with col2:
            now = datetime.now()
            default_start = now + timedelta(hours=1)
            minutes = (default_start.minute + 14) // 15 * 15
            default_start = default_start.replace(minute=0, second=0, microsecond=0) + timedelta(minutes=minutes)
            
            activity_time = st.time_input(
                "start time",
                value=default_start.time(),
                step=900,
            )
            duration = st.selectbox(
                "duration",
                durations,
                index=1,
                format_func=lambda minutes: f"{minutes} minutes",
            )
            capacity = st.number_input(
                "participant limit (0 = no limit)",
                min_value=0,
                max_value=100,
                value=0,
                step=1,
            )

        about = st.text_input("a lil' more maybe? (optional)", max_chars=120, placeholder="bring ya own racket.")
        visibility = st.radio(
            "who can see and join?",
            ["school-wide", "friends-only", "invite-only"],
            horizontal=True,
        )
        submitted = st.form_submit_button("create activity fr", use_container_width=True)

    if submitted:
        errors = []
        proposed_start = datetime.combine(activity_date, activity_time)
        if not activity_name.strip():
            errors.append("add an activity name.")
        if proposed_start <= datetime.now():
            errors.append("choose a future date and time.")
        if int(capacity) < 0:
            errors.append("nuh uh no negatives here.")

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
                "created_at": datetime.now().isoformat(timespec="seconds"),
            }
            st.session_state.activities.append(new_activity)
            st.session_state.suggested_id = None
            st.session_state.pending_page = "discover"
            st.session_state.saved_message = "saved!! ur activity is live :d"
            st.rerun()

elif page == "my activities":
    page_header("your plans", "my activities", "ur plans, all in one place. is ts tuff?")
    created = [a for a in st.session_state.activities if a["creator"] == user]
    joined = [a for a in st.session_state.activities if user in a["participants"]]

    total_col, joined_col, created_col = st.columns(3)
    total_col.metric("total plans", len(set(a["id"] for a in created + joined)))
    joined_col.metric("joined", len(joined))
    created_col.metric("created", len(created))
    st.divider()

    tab_joined, tab_created = st.tabs(["joined", "created"])
    with tab_joined:
        if not joined:
            st.markdown('<div class="empty-state"><h3>urm no plans yet.</h3><p>find one and hop on.</p></div>', unsafe_allow_html=True)
            if st.button("explore activities", key="explore_joined"):
                move_to("discover")
        else:
            for activity in sorted(joined, key=start_dt):
                render_activity(activity, show_manage=False)

    with tab_created:
        if not created:
            st.markdown("<div class=\"empty-state\"><h3>you haven't hosted anything.</h3><p>start something for ur ppl.</p></div>", unsafe_allow_html=True)
            if st.button("create ur first activity", key="create_first"):
                move_to("create")
        else:
            for activity in sorted(created, key=start_dt):
                render_activity(activity, show_manage=True)

elif page == "profile":
    page_header("profile", "make it urs.", "choose what you're into. recommendations can use these stuff.")
    selected = st.multiselect(
        "ya interests",
        interests,
        default=st.session_state.user_interests,
    )
    if st.button("save interests"):
        st.session_state.user_interests = selected
        st.success("saved.")

    st.divider()
    created_count = sum(a["creator"] == user for a in st.session_state.activities)
    joined_count = sum(user in a["participants"] for a in st.session_state.activities)
    c1, c2 = st.columns(2)
    c1.metric("activities created", created_count)
    c2.metric("activities joined", joined_count)

    st.markdown("### your interests")
    if selected:
        st.write(" · ".join(selected))
    else:
        st.caption("welp no interests selected yet.")

    st.divider()
    st.caption(
        "prototype tho: data is stored in streamlit session state. "
        "it is not a shared school-wide database. friends-only and invite-only access so... "
        "lists, authentication, and email verification are not implemented yea."
    )
