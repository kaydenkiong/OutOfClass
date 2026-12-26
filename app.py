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
# kayden kiong was here :D
# ok so design style is peak rn we aint gon change it no more fr lol :D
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


"""OutOfClass?! storage and business rules (standard library only)."""
import os, sqlite3, json, hashlib, hmac, secrets, csv, io
from contextlib import contextmanager, closing
from pathlib import Path
from datetime import datetime, date, time, timedelta
from zoneinfo import ZoneInfo
from uuid import uuid4

SG_TZ = ZoneInfo('Asia/Singapore')
LOCATIONS = ['InfoHub', 'Field', 'Atrium', 'Other']
CATEGORIES = ['Sports', 'Board/Card Games', 'Study/Homework', 'Creative', 'Chill', 'Other']
INTERESTS = ['Badminton', 'Basketball', 'Chess', 'Games', 'Gym', 'Music', 'Drawing', 'Study', 'Running', 'Volleyball', 'Coding', 'Chill']
DURATIONS = [15, 30, 45, 60, 90, 120]
VISIBILITIES = ['School-wide', 'Friends-only', 'Invite-only']
MAP = dict(zip(CATEGORIES, [INTERESTS[:2]+['Gym','Running','Volleyball'], ['Chess','Games'], ['Study','Coding'], ['Music','Drawing','Coding'], ['Chill'], []]))

class RuleError(Exception): pass

def require(ok, message):
    if not ok: raise RuleError(message)

def now(): return datetime.now(SG_TZ)
def stamp(): return now().isoformat(timespec='seconds')
def start_dt(a): return datetime.combine(date.fromisoformat(a['date']), time.fromisoformat(a['time']), tzinfo=SG_TZ)
def end_dt(a): return start_dt(a)+timedelta(minutes=int(a['duration']))
def status_of(a):
    if a.get('status') == 'cancelled': return 'CANCELLED'
    if a.get('status') == 'completed' or end_dt(a) <= now(): return 'ENDED'
    return 'UPCOMING' if start_dt(a)>now() else 'HAPPENING NOW'
def is_discoverable(a): return status_of(a) in ('UPCOMING','HAPPENING NOW')
def capacity(a): return int(a.get('capacity',0))
def members(a): return a.get('member_ids',[])
def full(a): return bool(capacity(a) and len(members(a))>=capacity(a))
def overlap(a,b): return start_dt(a)<end_dt(b) and start_dt(b)<end_dt(a)
def owned(a,u): return a.get('creator_id')==u and bool(u)
def involved(a,u): return owned(a,u) or u in members(a)

def normalize_email(value): return value.strip().casefold()
def password_hash(password,salt): return hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),600_000).hex()

def validate_details(d):
    d=dict(d)
    for key, maxlen in [('name',40),('about',120)]:
        d[key]=str(d.get(key,'')).strip(); require(len(d[key])<=maxlen,f'{key} is too long.')
    require(d['name'],'Add an activity name.')
    require(d.get('location') in LOCATIONS and d.get('category') in CATEGORIES,'Choose a valid category and location.')
    require(d.get('visibility') in VISIBILITIES,'Choose a valid visibility.')
    require(d.get('duration') in DURATIONS,'Choose a valid duration.')
    require(type(d.get('capacity')) is int and 0<=d['capacity']<=100,'Invalid participant limit.')
    require(start_dt(d)>now(),'Choose a future date and time.')
    tags=list(dict.fromkeys(str(t).strip()[:24] for t in d.get('tags',[]) if str(t).strip()))
    require(len(tags)<=8,'Use at most 8 tags.')
    return {k:d[k] for k in ('name','about','location','category','visibility','duration','capacity','date','time')} | {'tags':tags,'approval':bool(d.get('approval'))}

class Store:
    def __init__(self,path): self.path=str(path)
    @contextmanager
    def tx(self,write=False):
        with closing(sqlite3.connect(self.path,timeout=15)) as c:
            c.row_factory=sqlite3.Row
            c.execute('PRAGMA foreign_keys=ON')
            with c:
                c.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
                yield c
    def init(self):
        Path(self.path).parent.mkdir(parents=True,exist_ok=True)
        with self.tx(True) as c:
            for sql in [
                'CREATE TABLE IF NOT EXISTS activities(id TEXT PRIMARY KEY,data TEXT NOT NULL)',
                'CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY,email TEXT UNIQUE NOT NULL,name TEXT NOT NULL,salt TEXT NOT NULL,password TEXT NOT NULL,profile TEXT NOT NULL)',
                'CREATE TABLE IF NOT EXISTS friends(sender TEXT NOT NULL REFERENCES users(id),receiver TEXT NOT NULL REFERENCES users(id),status TEXT NOT NULL,PRIMARY KEY(sender,receiver))',
                'CREATE TABLE IF NOT EXISTS bookmarks(user_id TEXT REFERENCES users(id),activity_id TEXT REFERENCES activities(id) ON DELETE CASCADE,kind TEXT NOT NULL,PRIMARY KEY(user_id,activity_id,kind))',
                'CREATE TABLE IF NOT EXISTS notices(id TEXT PRIMARY KEY,user_id TEXT REFERENCES users(id),message TEXT NOT NULL,created TEXT NOT NULL,seen INTEGER DEFAULT 0)',
                'CREATE TABLE IF NOT EXISTS login_attempts(email TEXT PRIMARY KEY, failures INTEGER NOT NULL, until REAL NOT NULL)',
                'CREATE TABLE IF NOT EXISTS imports(source_key TEXT PRIMARY KEY,activity_id TEXT NOT NULL)']:
                c.execute(sql)
    def register(self,email,name,password,code):
        email=normalize_email(email); name=name.strip()
        expected=os.environ.get('OUTOFCLASS_SIGNUP_CODE',''); domain=os.environ.get('OUTOFCLASS_EMAIL_DOMAIN','').strip().lower().lstrip('@')
        require(bool(expected) and hmac.compare_digest(code.encode(),expected.encode()),'Registration requires a valid school access code.')
        require(len(email)<=254 and email.count('@')==1 and all(email.split('@')) and not any(x.isspace() for x in email),'Enter a valid email.')
        require(not domain or email.rsplit('@',1)[1]==domain,'Use the configured school email domain.')
        require(1<=len(name)<=24,'Enter a display name (1–24 chars).')
        require(12<=len(password)<=128,'Use a password of 12–128 characters.')
        salt=secrets.token_hex(16); digest=password_hash(password,salt); uid=str(uuid4())
        with self.tx(True) as c:
            require(not c.execute('SELECT 1 FROM users WHERE email=?',(email,)).fetchone(),'Account already exists.')
            c.execute('INSERT INTO users VALUES(?,?,?,?,?,?)',(uid,email,name,salt,digest,'{}'))
        return uid
    def login(self,email,password):
        email=normalize_email(email); require(len(email)<=254 and len(password)<=128,'Invalid credentials.')
        # Bound per-account retries; dummy hash avoids obvious unknown-account timing differences.
        with self.tx() as c:
            r=c.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone(); limit=c.execute('SELECT * FROM login_attempts WHERE email=?',(email,)).fetchone()
        require(not limit or limit['until']<=now().timestamp() or limit['failures']<5,'Too many attempts. Try again in 15 minutes.')
        digest=password_hash(password,r['salt'] if r else '00'*16)
        ok=bool(r and hmac.compare_digest(digest,r['password']))
        with self.tx(True) as c:
            if ok: c.execute('DELETE FROM login_attempts WHERE email=?',(email,))
            else:
                current=c.execute('SELECT * FROM login_attempts WHERE email=?',(email,)).fetchone(); ts=now().timestamp()
                count=current['failures']+1 if current and current['until']>ts else 1
                c.execute('INSERT INTO login_attempts VALUES(?,?,?) ON CONFLICT(email) DO UPDATE SET failures=excluded.failures,until=excluded.until',(email,count,ts+900))
        require(ok,'Invalid email or password.')
        return r['id']
    def change_password(self,u,old,new):
        require(12<=len(new)<=128 and len(old)<=128,'Use a password of 12–128 characters.')
        with self.tx(True) as c:
            r=c.execute('SELECT salt,password FROM users WHERE id=?',(u,)).fetchone()
            require(r and hmac.compare_digest(password_hash(old,r['salt']),r['password']),'Incorrect current password.')
            salt=secrets.token_hex(16)
            c.execute('UPDATE users SET salt=?,password=? WHERE id=?',(salt,password_hash(new,salt),u))
        return 'Password changed.'
    def profile(self,u):
        with self.tx() as c:
            r=c.execute('SELECT id,email,name,profile FROM users WHERE id=?',(u,)).fetchone()
            require(r,'Sign in again.'); return dict(r)|json.loads(r['profile'])
    def set_profile(self,u,name,interests,locations,durations,free):
        require(1<=len(name.strip())<=24,'Enter a display name.')
        require(set(interests)<=set(INTERESTS) and set(locations)<=set(LOCATIONS) and set(durations)<=set(DURATIONS),'Invalid preferences.')
        with self.tx(True) as c:
            c.execute('UPDATE users SET name=?,profile=? WHERE id=?',(name.strip(),json.dumps(dict(interests=interests,locations=locations,durations=durations,free=free)),u))
    def _all(self,c): return [json.loads(r[0]) for r in c.execute('SELECT data FROM activities')]
    def _get(self,c,aid):
        r=c.execute('SELECT data FROM activities WHERE id=?',(aid,)).fetchone(); require(r,'Activity no longer available.'); return json.loads(r[0])
    def _put(self,c,a): c.execute('UPDATE activities SET data=? WHERE id=?',(json.dumps(a),a['id']))
    def _friend_ids(self,c,u): return {r['receiver'] if r['sender']==u else r['sender'] for r in c.execute("SELECT * FROM friends WHERE status='accepted' AND (sender=? OR receiver=?)",(u,u))}
    def _can(self,c,a,u):
        if not u: return False
        if involved(a,u): return True
        if a.get('visibility','School-wide')=='School-wide': return True
        if u in a.get('invites',[]): return True
        return bool(a.get('visibility')=='Friends-only' and a.get('creator_id') in self._friend_ids(c,u))
    def snapshot(self,u):
        with self.tx() as c:
            friends=self._friend_ids(c,u)
            # Legacy names are never converted into account ownership or participant IDs.
            activities=[a for a in self._all(c) if self._can(c,a,u)]
            flags=list(c.execute('SELECT activity_id,kind FROM bookmarks WHERE user_id=?',(u,)))
            directory={r['id']:r['name'] for r in c.execute('SELECT id,name FROM users')}
            return activities,friends,{r[0] for r in flags if r[1]=='saved'},{r[0] for r in flags if r[1]=='hidden'},directory
    def _notify(self,c,u,msg):
        if u: c.execute('INSERT INTO notices(id,user_id,message,created) VALUES(?,?,?,?)',(str(uuid4()),u,msg,stamp()))
    def _audience(self,a): return set(members(a)+a.get('waitlist',[])+a.get('requests',[])+a.get('invites',[]))
    def _broadcast(self,c,a,msg):
        for u in self._audience(a): self._notify(c,u,msg)
    def notices(self,u):
        with self.tx() as c: return [dict(r) for r in c.execute('SELECT * FROM notices WHERE user_id=? ORDER BY created DESC LIMIT 100',(u,))]
    def read_notices(self,u):
        with self.tx(True) as c: c.execute('UPDATE notices SET seen=1 WHERE user_id=?',(u,))
    def _conflict(self,c,u,a): return any(b['id']!=a['id'] and involved(b,u) and is_discoverable(b) and overlap(a,b) for b in self._all(c))
    def create(self,u,details,repeat=1):
        d=validate_details(details); require(type(repeat) is int and 1<=repeat<=12,'Choose 1–12 occurrences.')
        with self.tx(True) as c:
            r=c.execute('SELECT name FROM users WHERE id=?',(u,)).fetchone(); require(r,'Sign in first.')
            ids=[]; series=str(uuid4()) if repeat>1 else None
            for i in range(repeat):
                a=d|dict(id=str(uuid4()),date=(date.fromisoformat(d['date'])+timedelta(weeks=i)).isoformat(),creator=r['name'],creator_id=u,participants=[],member_ids=[],waitlist=[],requests=[],invites=[],status='open',created_at=stamp(),series_id=series)
                require(not self._conflict(c,u,a),'This overlaps one of your activities.')
                c.execute('INSERT INTO activities VALUES(?,?)',(a['id'],json.dumps(a))); ids.append(a['id'])
            return ids
    def edit(self,u,aid,details):
        d=validate_details(details)
        with self.tx(True) as c:
            a=self._get(c,aid); require(owned(a,u) and status_of(a)=='UPCOMING','Only the host can edit an upcoming activity.')
            require(not d['capacity'] or d['capacity']>=len(members(a)),'Capacity cannot be below current participants.')
            # Do not silently change access/approval for an existing audience.
            require(not self._audience(a) or (d['visibility']==a['visibility'] and d['approval']==a.get('approval',False)),'Remove existing invitations/requests/participants before changing access.')
            changed=a|d
            for uid in [u]+members(a): require(not self._conflict(c,uid,changed),'New timing conflicts with a host or participant plan.')
            self._broadcast(c,changed,f"Updated: {changed['name']}")
            self._promote(c,changed); self._put(c,changed)
    def _eligible(self,c,a,u): return self._can(c,a,u) and not self._conflict(c,u,a) and not involved(a,u)
    def _promote(self,c,a):
        if not is_discoverable(a): return
        queue=a.setdefault('waitlist',[])
        while queue and not full(a):
            u=queue.pop(0)
            if self._eligible(c,a,u):
                a.setdefault('member_ids',[]).append(u); self._notify(c,u,f"You're off the waitlist: {a['name']}")
            else: self._notify(c,u,f"Couldn't promote you (access or timing): {a['name']}")
    def action(self,u,aid,action,target=None,reason=''):
        with self.tx(True) as c:
            a=self._get(c,aid); require(a.get('creator_id'),'Legacy activity is read-only.'); owner=owned(a,u)
            require(self._can(c,a,u),'Activity not available to you.')
            m=a.setdefault('member_ids',[]); q=a.setdefault('waitlist',[]); r=a.setdefault('requests',[]); inv=a.setdefault('invites',[])
            if action=='join':
                require(is_discoverable(a) and not involved(a,u) and u not in q and u not in r,'Already in, queued, or closed.')
                require(not self._conflict(c,u,a),'This overlaps one of your activities.')
                if a.get('approval'):
                    r.append(u); self._notify(c,a['creator_id'],f"New join request: {a['name']}"); msg='Request sent.'
                elif full(a): q.append(u); msg='Added to waitlist.'
                else: m.append(u); msg="You're in. See you there!"
                if u in inv and a['visibility']=='School-wide': inv.remove(u)
                if not a.get('approval'): self._notify(c,a['creator_id'],f"{'New waitlist entry' if u in q else 'New participant'}: {a['name']}")
            elif action in ('leave','withdraw'):
                require(is_discoverable(a),'Activity is closed.')
                require(u in m or u in q or u in r,'Nothing to leave.')
                for items in (m,q,r):
                    if u in items: items.remove(u)
                self._promote(c,a); self._notify(c,a['creator_id'],f"Participant or queue withdrawal: {a['name']}"); msg='Left.'
            elif action=='decline_invite':
                require(u in inv and u not in m,'No pending invitation.'); inv.remove(u); msg='Invitation declined.'
                for items in (q,r):
                    if u in items: items.remove(u)
            elif action in ('cancel','delete','complete'):
                require(owner,'Only the host can do that.')
                if action=='complete': require(status_of(a) in ('HAPPENING NOW','ENDED') and a.get('status')!='completed','Activity cannot be completed yet.')
                if action=='cancel': require(is_discoverable(a),'Activity already closed.')
                self._broadcast(c,a,f"{action.capitalize()}: {a['name']}"+(f' — {reason[:120]}' if reason else ''))
                if action=='delete': c.execute('DELETE FROM activities WHERE id=?',(aid,)); return 'Activity deleted.'
                a['status']='cancelled' if action=='cancel' else 'completed'; a['cancel_reason']=reason[:120] if action=='cancel' else ''; q.clear(); r.clear(); inv.clear(); msg='Activity updated.'
            elif action in ('invite','approve','reject','remove','revoke'):
                require(owner and is_discoverable(a),'Only the host of an open activity can do that.')
                if action=='invite':
                    require(target in self._friend_ids(c,u) and target not in inv and target not in m,'Choose a friend who is not already invited or joined.')
                    inv.append(target); self._notify(c,target,f"Invitation: {a['name']}"); msg='Invited.'
                elif action=='approve':
                    require(target in r and self._eligible(c,a,target),'Request is unavailable or conflicts with another plan.')
                    r.remove(target)
                    (q if full(a) else m).append(target); self._notify(c,target,f"Approved: {a['name']}"+(' (waitlisted)' if target in q else '')); msg='Approved.'
                elif action=='reject':
                    require(target in r,'Request no longer exists.'); r.remove(target); self._notify(c,target,f"Request declined: {a['name']}"); msg='Declined.'
                elif action=='revoke':
                    require(target in inv and target not in m,'Cannot revoke a joined participant.'); inv.remove(target)
                    for items in (q,r):
                        if target in items: items.remove(target)
                    self._notify(c,target,f"Invitation withdrawn: {a['name']}"); msg='Invitation withdrawn.'
                else:
                    require(target in m or target in q,'Participant no longer exists.')
                    for items in (m,q,inv):
                        if target in items: items.remove(target)
                    self._notify(c,target,f"Removed from: {a['name']}"); self._promote(c,a); msg='Removed.'
            else: raise RuleError('Unknown action.')
            self._put(c,a); return msg
    def flag(self,u,aid,kind):
        require(kind in ('saved','hidden'),'Invalid action.')
        with self.tx(True) as c:
            a=self._get(c,aid); require(self._can(c,a,u),'Activity not available.')
            if c.execute('DELETE FROM bookmarks WHERE user_id=? AND activity_id=? AND kind=?',(u,aid,kind)).rowcount: return 'Removed.'
            c.execute('INSERT INTO bookmarks VALUES(?,?,?)',(u,aid,kind)); return 'Saved.' if kind=='saved' else 'Hidden.'
    def friend_request(self,u,email):
        with self.tx(True) as c:
            r=c.execute('SELECT id FROM users WHERE email=?',(normalize_email(email),)).fetchone(); require(r and r[0]!=u,'No matching friend account.')
            v=r[0]; require(not c.execute('SELECT 1 FROM friends WHERE (sender=? AND receiver=?) OR (sender=? AND receiver=?)',(u,v,v,u)).fetchone(),'Connection or request already exists.')
            c.execute("INSERT INTO friends VALUES(?,?,'pending')",(u,v)); self._notify(c,v,'New friend request.')
    def connections(self,u):
        with self.tx() as c: return [dict(r) for r in c.execute('SELECT * FROM friends WHERE sender=? OR receiver=?',(u,u))]
    def friend_action(self,u,v,action):
        with self.tx(True) as c:
            if action=='accept':
                require(c.execute("UPDATE friends SET status='accepted' WHERE sender=? AND receiver=? AND status='pending'",(v,u)).rowcount,'No request to accept.'); self._notify(c,v,'Friend request accepted.')
            elif action=='remove':
                c.execute('DELETE FROM friends WHERE (sender=? AND receiver=?) OR (sender=? AND receiver=?)',(u,v,v,u))
                for a in self._all(c):
                    if a.get('visibility')!='Friends-only' or a.get('creator_id') not in (u,v): continue
                    other=v if owned(a,u) else u
                    if self._can(c,a,other): continue
                    changed=False
                    for k in ('waitlist','requests'):
                        if other in a.get(k,[]): a[k].remove(other); changed=True
                    if changed: self._notify(c,other,f"Access changed: {a['name']}"); self._put(c,a)
            else: raise RuleError('Invalid action.')
    def import_csv(self,u,text,admin_code):
        # Admin-only, preview/confirmation handled by UI. Host is the importing account.
        expected=os.environ.get('OUTOFCLASS_ADMIN_CODE','')
        require(self.profile(u)['email'] in admin_emails() and expected and hmac.compare_digest(admin_code,expected),'Admin access required.')
        reader=csv.DictReader(io.StringIO(text)); rows=list(reader); require(0<len(rows)<=200,'Import 1–200 rows.')
        parsed=[]
        for row in rows:
            key=(row.get('source_id') or '').strip(); require(key and len(key)<=200,'Every row needs a stable source_id.')
            d=validate_details(dict(name=row['name'],date=row['date'],time=row['time'],location=row['location'],category=row['category'],duration=int(row['duration']),capacity=int(row.get('capacity') or 0),about=row.get('about') or '',visibility='School-wide'))
            parsed.append((key,d))
        count=0
        with self.tx(True) as c:
            name=c.execute('SELECT name FROM users WHERE id=?',(u,)).fetchone()[0]
            for key,d in parsed:
                if c.execute('SELECT 1 FROM imports WHERE source_key=?',(key,)).fetchone(): continue
                a=d|dict(id=str(uuid4()),creator=name,creator_id=u,participants=[],member_ids=[],waitlist=[],requests=[],invites=[],status='open',created_at=stamp(),source='school CSV')
                c.execute('INSERT INTO activities VALUES(?,?)',(a['id'],json.dumps(a))); c.execute('INSERT INTO imports VALUES(?,?)',(key,a['id'])); count+=1
        return count

def admin_emails(): return {normalize_email(e) for e in os.environ.get('OUTOFCLASS_ADMIN_EMAILS','').split(',') if e.strip()}
def score(a,p,friends):
    interests=set(p.get('interests',[])); text=' '.join([a['name'],a.get('about',''),*a.get('tags',[])]).casefold()
    return (4*sum(i.casefold() in text for i in interests)+2*len(interests.intersection(MAP.get(a['category'],[])))+2*(a['location'] in p.get('locations',[]))+2*(a['duration'] in p.get('durations',[]))+2*bool(set(members(a)+[a.get('creator_id')]) & friends)+min(len(members(a)),3))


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


store=Store(DB_PATH)
try:
    store.init()
except (sqlite3.Error,OSError):
    st.error("Couldn't load activities rn. Try refreshing in a bit."); st.stop()

def attempt(fn,*args,**kwargs):
    try: return True,fn(*args,**kwargs)
    except RuleError as e: st.error(str(e))
    except (sqlite3.Error,OSError,ValueError,KeyError,TypeError): st.error("Couldn't finish that rn. Check the details and try again.")
    return False,None

def run(fn,*args,**kwargs):
    ok,result=attempt(fn,*args,**kwargs)
    if ok:
        st.session_state.activity_message=result if isinstance(result,str) else 'Saved.'
        st.rerun()

def move_to(page):
    st.session_state.pending_page=page; st.rerun()

def page_header(kicker,title,subtitle):
    st.markdown(f'<div class="brand-kicker">OUTOFCLASS?! / {kicker}</div>',unsafe_allow_html=True)
    st.title(title); st.markdown(subtitle)

if not st.session_state.get('uid'):
    st.markdown(f'<div class="hero"><div class="hero-mark">?!</div><div class="brand-kicker" style="color:{LIME};">student activity feed / SST</div><h1>Ya boreddd??</h1><p>Find something to do with ppl around ya.</p></div>',unsafe_allow_html=True)
    login_tab,signup_tab=st.tabs(['Sign in','Create account'])
    with login_tab:
        with st.form('login'):
            email=st.text_input('Email',max_chars=254); password=st.text_input('Password',type='password',max_chars=128)
            if st.form_submit_button('Sign in'):
                ok,uid=attempt(store.login,email,password)
                if ok: st.session_state.uid=uid; st.rerun()
    with signup_tab:
        if not os.environ.get('OUTOFCLASS_SIGNUP_CODE'):
            st.info('Registration is closed until the school access code is configured.')
        else:
            with st.form('signup'):
                email=st.text_input('Email',max_chars=254); name=st.text_input('Display name',max_chars=24); password=st.text_input('Password (12+ characters)',type='password',max_chars=128); code=st.text_input('School access code',type='password')
                if st.form_submit_button('Create account'):
                    ok,uid=attempt(store.register,email,name,password,code)
                    if ok: st.session_state.uid=uid; st.rerun()
            st.caption('Use a unique password, not your school account password. Email ownership is not verified in this prototype.')
    st.stop()

uid=st.session_state.uid
ok,profile=attempt(store.profile,uid)
if not ok:
    if st.button('Sign out'): st.session_state.clear(); st.rerun()
    st.stop()
user=profile['name']
ok,snapshot=attempt(store.snapshot,uid)
if not ok: st.stop()
activities,friends,saved,hidden,directory=snapshot

def label(u): return directory.get(u,'Student')+' · '+str(u)[:8]
def host(a): return directory.get(a.get('creator_id'),a.get('creator','Student'))
def eligible(a):
    return a.get('creator_id') and is_discoverable(a) and not involved(a,uid) and uid not in a.get('waitlist',[]) and uid not in a.get('requests',[]) and not full(a) and not any(involved(b,uid) and is_discoverable(b) and a['id']!=b['id'] and overlap(a,b) for b in activities)

def action(a,verb,target=None,reason=''): run(store.action,uid,a['id'],verb,target,reason)

if 'page' not in st.session_state: st.session_state.page='Discover'
if 'pending_page' in st.session_state: st.session_state.page=st.session_state.pop('pending_page')
with st.sidebar:
    st.markdown('## OutOfClass?!'); st.caption("yep a lil' less ded time."); st.divider()
    st.caption('Display name'); st.write(user)
    st.radio('Navigate',['Discover','Create','My Activities','Profile'],key='page',label_visibility='collapsed')
    st.divider(); st.caption('Find smth to do with people around you :D')
    st.markdown(f'<div style="font-family:IBM Plex Mono,monospace;font-size:.65rem;color:{MUTED};letter-spacing:.08em;">student-driven · SST</div>',unsafe_allow_html=True)
    if st.button('Refresh activities'): st.rerun()
    if st.button('Sign out'): st.session_state.clear(); st.rerun()
if 'activity_message' in st.session_state: st.toast(st.session_state.pop('activity_message'))


def render_activity(a,scope,show_manage=False,compact=False):
    key=scope+'_'+a['id']; status=status_of(a); owner=owned(a,uid); joined=uid in members(a); legacy=not a.get('creator_id')
    count=len(a.get('participants',[])) if legacy else len(members(a)); cap=capacity(a)
    left,right=st.columns([5,1.15],vertical_alignment='center')
    with left:
        tag_class='pill-orange' if status=='HAPPENING NOW' else 'pill-blue' if status=='CANCELLED' else 'pill'
        st.markdown(f'<span class="{tag_class}">{status}</span> <span class="section-kicker">{escape(a["category"].upper())}</span>',unsafe_allow_html=True)
        st.markdown(f'<div class="activity-name">{escape(str(a["name"]))}</div>',unsafe_allow_html=True)
        when=start_dt(a).strftime('%a, %d %b · %H:%M')
        st.markdown(f'<div class="activity-meta">{when} · {int(a["duration"])} min · {escape(a["location"])}</div>',unsafe_allow_html=True)
        st.caption(f'Hosted by {host(a)} · {count} joined'+(f' / {cap} max' if cap else ' · no limit'))
        if a.get('about') and not compact: st.write(a['about'])
        if a.get('tags'): st.caption(' · '.join(a['tags']))
        if a.get('cancel_reason'): st.write('Cancelled: '+a['cancel_reason'])
        if a.get('source'): st.caption('School activity data')
        if a.get('waitlist') and not legacy: st.caption(f'{len(a["waitlist"])} waiting')
        if a.get('approval'): st.caption('Host approval required')
        if legacy: st.caption('Legacy activity · read-only')
    with right:
        if owner: st.caption('YOUR ACTIVITY')
        elif legacy: st.caption('READ ONLY')
        elif joined:
            if is_discoverable(a) and st.button('Leave',key=key+'_leave',type='secondary'): action(a,'leave')
            else: st.caption('JOINED')
        elif uid in a.get('waitlist',[]) or uid in a.get('requests',[]):
            if uid in a.get('waitlist',[]): st.caption(f'WAITLIST #{a["waitlist"].index(uid)+1}')
            else: st.caption('REQUESTED')
            if is_discoverable(a) and st.button('Withdraw',key=key+'_withdraw'): action(a,'withdraw')
        elif is_discoverable(a):
            if st.button('Request' if a.get('approval') else 'Waitlist' if full(a) else 'Join',key=key+'_join'): action(a,'join')
        else: st.caption('CLOSED')
        if st.button('Unsave' if a['id'] in saved else 'Save',key=key+'_save',type='secondary'): run(store.flag,uid,a['id'],'saved')
    if uid in a.get('invites',[]) and not involved(a,uid) and is_discoverable(a):
        if st.button('Decline invitation',key=key+'_decline'): action(a,'decline_invite')
    if scope in ('feed','hidden'):
        if st.button('Unhide' if a['id'] in hidden else 'Hide',key=key+'_hide',type='secondary'): run(store.flag,uid,a['id'],'hidden')
    if owner and show_manage:
        with st.expander('Manage activity'):
            c1,c2=st.columns(2)
            with c1:
                if status=='UPCOMING' and st.button('Edit',key=key+'_edit'):
                    st.session_state.pop('duplicate_id',None); st.session_state.edit_id=a['id']; move_to('Create')
                if st.button('Duplicate',key=key+'_copy'):
                    st.session_state.pop('edit_id',None); st.session_state.duplicate_id=a['id']; move_to('Create')
            with c2:
                if status in ('HAPPENING NOW','ENDED') and a.get('status') not in ('completed','cancelled') and st.button('Mark complete',key=key+'_complete'): action(a,'complete')
            if is_discoverable(a):
                reason=st.text_input('Cancellation reason (optional)',max_chars=120,key=key+'_reason')
                if st.button('Cancel',key=key+'_cancel',type='secondary'): action(a,'cancel',reason=reason)
                choices=sorted(friends-set(a.get('invites',[]))-set(members(a)),key=label)
                if choices:
                    target=st.selectbox('Invite friend',choices,format_func=label,key=key+'_invite_select')
                    if st.button('Invite',key=key+'_invite'): action(a,'invite',target)
                for kind,verb in [('requests','approve'),('member_ids','remove'),('waitlist','remove'),('invites','revoke')]:
                    ids=a.get(kind,[])
                    if kind=='invites': ids=[v for v in ids if v not in members(a)]
                    if ids:
                        st.caption({'requests':'Join requests','member_ids':'Participants','waitlist':'Waitlist','invites':'Invited'}[kind])
                        for v in ids:
                            x,y,z=st.columns([3,1,1]); x.write(label(v))
                            if y.button(verb.capitalize(),key=f'{key}_{kind}_{v}_{verb}'): action(a,verb,v)
                            if kind=='requests' and z.button('Decline',key=f'{key}_{v}_reject'): action(a,'reject',v)
            confirmed=st.checkbox('Permanently delete this activity',key=key+'_confirm')
            if st.button('Delete',key=key+'_delete',disabled=not confirmed): action(a,'delete')
    st.divider()

page=st.session_state.page
if page=='Discover':
    if 'saved_message' in st.session_state: st.success(st.session_state.pop('saved_message'))
    st.markdown(f'''<div class="hero">
          <div class="hero-mark">?!</div>
          <div class="brand-kicker" style="color:{LIME};">student activity feed / SST</div>
          <h1>Yoo {escape(user)}, ya boreddd gng??<br>Wats da move?</h1>
          <p>Find something to do with ppl around ya.</p>
        </div>''',unsafe_allow_html=True)
    top_a,top_b=st.columns([4,1],vertical_alignment='center')
    with top_a: st.markdown('### Find ur next thing')
    with top_b:
        if st.button('Surprise me',use_container_width=True):
            options=[a for a in activities if a['id'] not in hidden and eligible(a)]
            st.session_state.suggested_id=random.choices(options,weights=[1+score(a,profile,friends) for a in options],k=1)[0]['id'] if options else 'NONE'
    suggested=st.session_state.get('suggested_id')
    if suggested=='NONE': st.info('No open activities to suggest right now. Wanna start smth?')
    elif suggested:
        picked=next((a for a in activities if a['id']==suggested and a['id'] not in hidden and eligible(a)),None)
        if picked:
            st.markdown(f'<div style="background:{LIME};padding:.8rem 1rem;border-radius:3px;color:{INK};font-weight:600;">TRY THIS → {escape(picked["name"])} · {escape(picked["location"])} · {start_dt(picked).strftime("%H:%M")}</div>',unsafe_allow_html=True)
            if st.button('Request to join suggestion' if picked.get('approval') else 'Join suggestion'): action(picked,'join')
        else: st.caption('That suggestion is no longer available. Try again.')
    st.divider()
    search=st.text_input('Search activities',placeholder='Name, description, host or tag')
    f1,f2,f3,f4=st.columns([1.2,1,1,1.2])
    with f1: time_filter=st.selectbox('When',['Any time','Happening now','Next 30 min','Next hour','After school','My free time'])
    with f2: category_filter=st.selectbox('Category',['All']+CATEGORIES)
    with f3: location_filter=st.selectbox('Location',['All']+LOCATIONS)
    with f4: sort_filter=st.selectbox('Sort',['Soonest','Recently created','Most spaces','For you','Popular'])
    friend_only=st.checkbox('Friends activity feed'); open_only=st.checkbox('Only activities I can join')
    feed=[a for a in activities if is_discoverable(a) and a['id'] not in hidden]
    current=now()
    if time_filter=='Happening now': feed=[a for a in feed if status_of(a)=='HAPPENING NOW']
    elif time_filter in ('Next 30 min','Next hour'):
        delta=timedelta(minutes=30 if time_filter=='Next 30 min' else 60); feed=[a for a in feed if status_of(a)=='HAPPENING NOW' or current<=start_dt(a)<=current+delta]
    elif time_filter=='After school': feed=[a for a in feed if start_dt(a).hour>=14]
    elif time_filter=='My free time':
        free=profile.get('free',{}); days=free.get('days',[])
        feed=[a for a in feed if start_dt(a).strftime('%A') in days and start_dt(a).date()==end_dt(a).date() and free.get('start','00:00')<=start_dt(a).strftime('%H:%M') and end_dt(a).strftime('%H:%M')<=free.get('end','00:00') and eligible(a)]
        if not days: st.caption('Set your free periods in Profile first.')
    if category_filter!='All': feed=[a for a in feed if a['category']==category_filter]
    if location_filter!='All': feed=[a for a in feed if a['location']==location_filter]
    if search.strip(): feed=[a for a in feed if all(w in ' '.join([a['name'],a.get('about',''),host(a),*a.get('tags',[])]).casefold() for w in search.casefold().split())]
    if friend_only: feed=[a for a in feed if set(members(a)+[a.get('creator_id')]) & friends]
    if open_only: feed=[a for a in feed if eligible(a)]
    if sort_filter=='Soonest': feed.sort(key=start_dt)
    elif sort_filter=='Recently created': feed.sort(key=lambda a:a.get('created_at',''),reverse=True)
    elif sort_filter=='Most spaces': feed.sort(key=lambda a:float('inf') if not capacity(a) else capacity(a)-len(members(a)),reverse=True)
    elif sort_filter=='Popular': feed.sort(key=lambda a:len(members(a)),reverse=True)
    else: feed.sort(key=lambda a:(not bool(eligible(a)),-score(a,profile,friends),start_dt(a)))
    st.caption(f"{len(feed)} activit{'y' if len(feed)==1 else 'ies'} found{' :C' if not feed else ''}")
    if not feed:
        st.markdown('<div class="empty-state"><h3>Yea nun lined up lwk...</h3><p>The feed is quiet. Start a small somethin; sum1 might be down yk.</p></div>',unsafe_allow_html=True)
        if st.button('Create an activity'): move_to('Create')
    for a in feed: render_activity(a,'feed')

elif page=='Create':
    edit_id=st.session_state.get('edit_id'); dup_id=st.session_state.get('duplicate_id')
    source=next((a for a in activities if a['id'] in (edit_id,dup_id) and owned(a,uid)),{})
    editing=bool(source and edit_id==source['id'])
    if editing and status_of(source)!='UPCOMING': st.warning('This activity can no longer be edited.'); source={}; editing=False
    page_header('CREATE','Start something.' if not editing else 'Edit activity',"Can't find anything? Put a plan out there." if not editing else 'Update ur plan.')
    st.markdown(f'<div style="background:{COBALT};color:white;padding:.7rem 1rem;border-radius:3px;font-family:IBM Plex Mono,monospace;font-size:.7rem;letter-spacing:.06em;">shld take u under 30 secs gng :D.</div>',unsafe_allow_html=True)
    st.write('')
    current=now(); default=(current+timedelta(hours=1)); default=default.replace(minute=0,second=0,microsecond=0)+timedelta(minutes=((default.minute+14)//15)*15)
    if editing: default=start_dt(source)
    with st.form('create_activity_form_'+str(source.get('id','new'))+str(editing)):
        name=st.text_input('Add activity name',value=source.get('name',''),max_chars=40,placeholder='Anyone down for badminton?')
        col1,col2=st.columns(2)
        with col1:
            d=st.date_input('Date',min_value=current.date(),value=max(current.date(),default.date()))
            loc=st.selectbox('Location',LOCATIONS,index=LOCATIONS.index(source.get('location',LOCATIONS[0])))
            cat=st.selectbox('Category',CATEGORIES,index=CATEGORIES.index(source.get('category',CATEGORIES[0])))
        with col2:
            t=st.time_input('Start time',value=default.time().replace(tzinfo=None),step=900)
            duration=st.selectbox('Duration',DURATIONS,index=DURATIONS.index(source.get('duration',30)),format_func=lambda n:f'{n} minutes')
            cap=st.number_input('Participant limit (0 = no limit)',min_value=0,max_value=100,value=capacity(source),step=1)
        about=st.text_input("A lil' more maybe? (optional)",value=source.get('about',''),max_chars=120,placeholder='Bring ya own racket.')
        visibility=st.radio('Who can see and join?',VISIBILITIES,index=VISIBILITIES.index(source.get('visibility','School-wide')),horizontal=True)
        with st.expander('More options'):
            tags=st.text_input('Tags (comma separated)',value=', '.join(source.get('tags',[])),max_chars=200)
            approval=st.checkbox('Require host approval',value=source.get('approval',False))
            repeat=1 if editing else st.number_input('Weekly occurrences (1 = once)',min_value=1,max_value=12,value=1,step=1)
        submitted=st.form_submit_button('Save changes' if editing else 'Create activity fr',use_container_width=True)
    if submitted:
        details=dict(name=name,date=d.isoformat(),time=t.isoformat(),location=loc,category=cat,duration=duration,capacity=int(cap),about=about,visibility=visibility,tags=tags.split(','),approval=approval)
        ok,_=attempt(store.edit,uid,source['id'],details) if editing else attempt(store.create,uid,details,int(repeat))
        if ok:
            for k in ('edit_id','duplicate_id','suggested_id'): st.session_state.pop(k,None)
            st.session_state.saved_message='Saved!! Ur activity is live :D'; move_to('Discover')
    if source and st.button('Back to My Activities'):
        st.session_state.pop('edit_id',None); st.session_state.pop('duplicate_id',None); move_to('My Activities')

elif page=='My Activities':
    page_header('YOUR PLANS','My Activities','Ur plans, all in one place. Is ts tuff?')
    created=[a for a in activities if owned(a,uid)]; joined=[a for a in activities if uid in members(a)]
    c1,c2,c3=st.columns(3); c1.metric('Total plans',len(created)+len(joined)); c2.metric('Joined',len(joined)); c3.metric('Created',len(created)); st.divider()
    tabs=st.tabs(['Joined','Created','Saved','Invitations','Waitlist','Calendar','Hidden'])
    groups=[joined,created,[a for a in activities if a['id'] in saved],[a for a in activities if uid in a.get('invites',[]) and not involved(a,uid) and is_discoverable(a) and uid not in a.get('requests',[]) and uid not in a.get('waitlist',[])],[a for a in activities if uid in a.get('waitlist',[]) or uid in a.get('requests',[])],None,[a for a in activities if a['id'] in hidden]]
    for i,(tab,group) in enumerate(zip(tabs,groups)):
        with tab:
            if i==5:
                selected=st.date_input('Calendar date',value=now().date(),key='calendar_date'); agenda=[a for a in created+joined if start_dt(a).date()<=selected<=end_dt(a).date()]
                if not agenda: st.caption('No plans on this day.')
                for a in sorted(agenda,key=start_dt): st.write(f'{start_dt(a):%H:%M}–{end_dt(a):%H:%M} · {a["name"]} · {status_of(a)}')
                # Export actual personal schedule, with timezone explicitly represented in UTC.
                from datetime import timezone
                def ical(v): return str(v).replace('\\','\\\\').replace('\n','\\n').replace('\r','').replace(',','\\,').replace(';','\\;')
                lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//OutOfClass//Activities//EN']
                for a in created+joined:
                    if status_of(a)=='CANCELLED': continue
                    lines+=['BEGIN:VEVENT','UID:'+a['id']+'@outofclass','DTSTAMP:'+now().astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ'),'DTSTART:'+start_dt(a).astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ'),'DTEND:'+end_dt(a).astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ'),'SUMMARY:'+ical(a['name']),'LOCATION:'+ical(a['location']),'END:VEVENT']
                st.download_button('Export calendar',data='\r\n'.join(lines+['END:VCALENDAR','']),file_name='outofclass.ics',mime='text/calendar')
            elif not group:
                if i==0:
                    st.markdown('<div class="empty-state"><h3>Urm no plans yet.</h3><p>Find one and hop on.</p></div>',unsafe_allow_html=True)
                    if st.button('Explore activities',key='explore_joined'): move_to('Discover')
                elif i==1:
                    st.markdown("<div class=\"empty-state\"><h3>You haven't hosted anything.</h3><p>Start something for ur ppl.</p></div>",unsafe_allow_html=True)
                    if st.button('Create ur first activity',key='create_first'): move_to('Create')
                else: st.caption('Nothing here yet.')
            else:
                for a in sorted(group,key=start_dt): render_activity(a,['joined','created','saved','invitations','queue','calendar','hidden'][i],show_manage=i==1)

elif page=='Profile':
    page_header('PROFILE','Make it urs.',"Choose what you're into. Recommendations can use these stuff.")
    preferences,social,notifications,stats=st.tabs(['Preferences','Friends','Notifications','Stats'])
    with preferences:
        with st.form('profile'):
            name=st.text_input('Display name',value=user,max_chars=24)
            selected=st.multiselect('Ya interests',INTERESTS,default=profile.get('interests',[]))
            places=st.multiselect('Preferred locations',LOCATIONS,default=profile.get('locations',[]))
            durations=st.multiselect('Preferred durations',DURATIONS,default=profile.get('durations',[]),format_func=lambda n:f'{n} min')
            free=profile.get('free',{}); days=st.multiselect('Free days',['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'],default=free.get('days',[]))
            start=st.time_input('Free from',value=time.fromisoformat(free.get('start','14:00'))); end=st.time_input('Free until',value=time.fromisoformat(free.get('end','16:00')))
            if st.form_submit_button('Save interests'):
                if days and start>=end: st.error('Choose a free time ending after it starts.')
                else: run(store.set_profile,uid,name,selected,places,durations,dict(days=days,start=start.strftime('%H:%M'),end=end.strftime('%H:%M')))
        st.markdown('### Your interests'); st.write(' · '.join(profile.get('interests',[])) or 'Welp no interests selected yet.')
        with st.expander('Change password'):
            with st.form('change_password',clear_on_submit=True):
                old=st.text_input('Current password',type='password',max_chars=128); new=st.text_input('New password',type='password',max_chars=128)
                if st.form_submit_button('Change password'): run(store.change_password,uid,old,new)
    with social:
        with st.form('friend_request'):
            email=st.text_input('Friend email',max_chars=254)
            if st.form_submit_button('Add friend'): run(store.friend_request,uid,email)
        ok,connections=attempt(store.connections,uid)
        if ok:
            for r in connections:
                v=r['receiver'] if r['sender']==uid else r['sender']; incoming=r['receiver']==uid and r['status']=='pending'
                st.write(label(v)+' · '+('Friend' if r['status']=='accepted' else 'Incoming request' if incoming else 'Request sent'))
                a,b=st.columns(2)
                if incoming and a.button('Accept',key='accept_'+v): run(store.friend_action,uid,v,'accept')
                if b.button('Remove' if r['status']=='accepted' else 'Decline' if incoming else 'Withdraw',key='friend_remove_'+v): run(store.friend_action,uid,v,'remove')
    with notifications:
        ok,notices=attempt(store.notices,uid)
        if ok:
            st.caption(f'{sum(not n["seen"] for n in notices)} unread in latest 100')
            if st.button('Mark all as read'): run(store.read_notices,uid)
            for n in notices: st.write(('• ' if not n['seen'] else '')+n['message']); st.caption(n['created'])
    with stats:
        created=[a for a in activities if owned(a,uid)]; joined=[a for a in activities if uid in members(a)]
        c1,c2=st.columns(2); c1.metric('Activities created',len(created)); c2.metric('Activities joined',len(joined))
        st.metric('Total host sign-ups',sum(len(members(a)) for a in created)); st.metric('Ended or completed plans',sum(status_of(a)=='ENDED' for a in created+joined))
        st.markdown('### Activity history'); counts={c:sum(a['category']==c for a in created+joined) for c in CATEGORIES}; st.bar_chart([{'Category':k,'Plans':v} for k,v in counts.items()],x='Category',y='Plans')
        st.caption('Sign-ups are not verified attendance.')
        st.markdown('### Visible activity trends'); trends={}
        for a in activities:
            if a.get('visibility')=='School-wide' and a.get('creator_id'):
                month=a['date'][:7]; trends[month]=trends.get(month,0)+len(members(a))
        if trends: st.bar_chart([{'Month':k,'Sign-ups':v} for k,v in sorted(trends.items())],x='Month',y='Sign-ups')
        else: st.caption('Not enough activity data yet.')
        st.caption('Monthly sign-ups for current school-wide records; not attendance.')
        if profile['email'] in admin_emails():
            with st.expander('Import school activity data'):
                st.caption('CSV exported from school-approved data. Do not upload personal survey responses.')
                upload=st.file_uploader('Activity CSV',type=['csv']); admin_code=st.text_input('Admin import code',type='password')
                st.code('source_id,name,date,time,duration,location,category,capacity,about',language='text')
                confirmed=st.checkbox('I have checked these are approved school activity listings.')
                if st.button('Import activities',disabled=not (upload and confirmed)):
                    if upload.size>500_000: st.error('CSV is too large.')
                    else:
                        ok,count=attempt(lambda:store.import_csv(uid,upload.getvalue().decode('utf-8-sig'),admin_code))
                        if ok: st.success(f'Imported {count} new activities.'); st.caption('Refresh to see the new records.')
    st.divider(); st.caption('Prototype tho: activities are stored in SQLite. On Render, attach a persistent disk to keep data across deploys/restarts. Email ownership is not verified; notifications are in-app only.')
