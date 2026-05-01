from __future__ import annotations

import csv
import json
import sqlite3
import uuid
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path

import streamlit as st


BASE_DIR = Path(__file__).parent
ASSET_DIR = BASE_DIR / "assets"
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
DB_PATH = DATA_DIR / "aapin_showcase.db"

AI_CONNECTIONS = ["Translate", "Explain", "AI Image"]
SHOWCASE_STATUS = ["No AI Please", "Needs AI Help", "AI-Assisted Result"]
STATUS_LABELS = {
    "No AI Please": "No AI Please",
    "Needs AI Help": "Needs AI",
    "AI-Assisted Result": "AI-Assisted",
}
IDEA_CATEGORIES = ["Culture & Heritage", "Education", "Community Care", "Small Business", "Access & Language"]
SHOWCASE_CATEGORIES = ["Story", "Proverb", "Tradition", "Art", "Festival", "Recipe", "Memory"]


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def ensure_dirs() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    UPLOAD_DIR.mkdir(exist_ok=True)


def connect() -> sqlite3.Connection:
    ensure_dirs()
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    return conn


@st.cache_resource
def db() -> sqlite3.Connection:
    return connect()


def init_db() -> None:
    conn = db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS ideas (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            author TEXT NOT NULL,
            stage TEXT NOT NULL,
            votes INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS showcase (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            heritage TEXT NOT NULL,
            origin_culture TEXT NOT NULL,
            author TEXT NOT NULL,
            webinar_consent TEXT NOT NULL,
            source TEXT NOT NULL,
            ai_mode TEXT NOT NULL,
            status TEXT NOT NULL,
            connections TEXT NOT NULL,
            original_ai_mode TEXT NOT NULL,
            original_status TEXT NOT NULL,
            original_connections TEXT NOT NULL,
            converted_from_needs_ai INTEGER NOT NULL DEFAULT 0,
            converted_at TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL DEFAULT '',
            ai_text TEXT NOT NULL DEFAULT '',
            speaking_guide TEXT NOT NULL DEFAULT '',
            resource TEXT NOT NULL DEFAULT '',
            image_path TEXT NOT NULL DEFAULT '',
            applause INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
        """
    )
    seed_if_empty()


def seed_if_empty() -> None:
    conn = db()
    if conn.execute("SELECT COUNT(*) FROM ideas").fetchone()[0] == 0:
        conn.executemany(
            """
            INSERT INTO ideas (id, title, description, category, author, stage, votes, created_at)
            VALUES (:id, :title, :description, :category, :author, :stage, :votes, :created_at)
            """,
            [
                {
                    "id": "seed-heritage",
                    "title": "Heritage language story helper",
                    "description": "Families submit proverbs, recipes, or elder stories and get bilingual summaries, pronunciation help, and classroom-friendly prompts.",
                    "category": "Culture & Heritage",
                    "author": "AAPIN",
                    "stage": "Ready to test",
                    "votes": 12,
                    "created_at": "2026-05-01T04:00:00+00:00",
                },
                {
                    "id": "seed-care",
                    "title": "Resource navigator for new arrivals",
                    "description": "A multilingual assistant that explains local services, school forms, health resources, and community events in plain language.",
                    "category": "Access & Language",
                    "author": "Community care pod",
                    "stage": "Needs partners",
                    "votes": 9,
                    "created_at": "2026-05-01T04:05:00+00:00",
                },
                {
                    "id": "seed-business",
                    "title": "Small business menu and flyer studio",
                    "description": "Help neighborhood restaurants and shops translate menus, create event flyers, and test social posts while keeping their voice.",
                    "category": "Small Business",
                    "author": "ERG member",
                    "stage": "Spark",
                    "votes": 7,
                    "created_at": "2026-05-01T04:10:00+00:00",
                },
            ],
        )
    if conn.execute("SELECT COUNT(*) FROM showcase").fetchone()[0] == 0:
        conn.executemany(
            """
            INSERT INTO showcase (
                id, title, category, heritage, origin_culture, author, webinar_consent,
                source, ai_mode, status, connections, original_ai_mode, original_status,
                original_connections, converted_from_needs_ai, converted_at, updated_at,
                ai_text, speaking_guide, resource, image_path, applause, created_at
            )
            VALUES (
                :id, :title, :category, :heritage, :origin_culture, :author, :webinar_consent,
                :source, :ai_mode, :status, :connections, :original_ai_mode, :original_status,
                :original_connections, :converted_from_needs_ai, :converted_at, :updated_at,
                :ai_text, :speaking_guide, :resource, :image_path, :applause, :created_at
            )
            """,
            [
                {
                    "id": "seed-no-ai-legacy",
                    "title": "Why we keep this story unchanged",
                    "category": "Story",
                    "heritage": "Family legacy",
                    "origin_culture": "AAPI diaspora",
                    "author": "Member reflection",
                    "webinar_consent": "Maybe",
                    "source": "A member shares a family migration story and asks that it be heard in their own words before any AI transformation is considered.",
                    "ai_mode": "No AI Please",
                    "status": "No AI Please",
                    "connections": "[]",
                    "original_ai_mode": "No AI Please",
                    "original_status": "No AI Please",
                    "original_connections": "[]",
                    "converted_from_needs_ai": 0,
                    "converted_at": "",
                    "updated_at": "",
                    "ai_text": "",
                    "speaking_guide": "",
                    "resource": "",
                    "image_path": "",
                    "applause": 18,
                    "created_at": "2026-05-01T05:06:00+00:00",
                },
                {
                    "id": "seed-ai-help-proverb",
                    "title": "Grandmother's patience proverb",
                    "category": "Proverb",
                    "heritage": "Family wisdom",
                    "origin_culture": "East Asian family tradition",
                    "author": "Language table",
                    "webinar_consent": "Yes",
                    "source": "A short family proverb about how patient work turns into lasting harvest.",
                    "ai_mode": "With AI",
                    "status": "Needs AI Help",
                    "connections": json.dumps(["Translate", "Explain"]),
                    "original_ai_mode": "With AI",
                    "original_status": "Needs AI Help",
                    "original_connections": json.dumps(["Translate", "Explain"]),
                    "converted_from_needs_ai": 0,
                    "converted_at": "",
                    "updated_at": "",
                    "ai_text": "Requested AI help: translate the proverb, preserve key cultural terms, explain the meaning, and suggest a reflection prompt for younger family members.",
                    "speaking_guide": "Speaking guide: say the key phrase slowly first, then repeat it in two natural rhythm groups.",
                    "resource": "",
                    "image_path": "",
                    "applause": 16,
                    "created_at": "2026-05-01T05:10:00+00:00",
                },
                {
                    "id": "seed-ai-image-art",
                    "title": "Textile pattern portrait",
                    "category": "Art",
                    "heritage": "Visual arts",
                    "origin_culture": "Pacific and Southeast Asian inspired",
                    "author": "Creative guild",
                    "webinar_consent": "Yes",
                    "source": "A member describes fabric borders, mountain colors, jasmine flowers, and a portrait of three generations.",
                    "ai_mode": "With AI",
                    "status": "AI-Assisted Result",
                    "connections": json.dumps(["AI Image", "Explain"]),
                    "original_ai_mode": "With AI",
                    "original_status": "AI-Assisted Result",
                    "original_connections": json.dumps(["AI Image", "Explain"]),
                    "converted_from_needs_ai": 0,
                    "converted_at": "",
                    "updated_at": "",
                    "ai_text": "AI-assisted result: an image prompt using member-approved symbols, layered textile borders, warm family portrait composition, and respectful cultural guardrails.",
                    "speaking_guide": "",
                    "resource": "assets/aapi-ai-showcase.png",
                    "image_path": "",
                    "applause": 12,
                    "created_at": "2026-05-01T05:22:00+00:00",
                },
            ],
        )
    conn.commit()


def rows(query: str, params: tuple = ()) -> list[dict]:
    return [dict(row) for row in db().execute(query, params).fetchall()]


def one(query: str, params: tuple = ()) -> dict | None:
    row = db().execute(query, params).fetchone()
    return dict(row) if row else None


def execute(query: str, params: dict | tuple = ()) -> None:
    db().execute(query, params)
    db().commit()


def parse_connections(value: str | list[str]) -> list[str]:
    if isinstance(value, list):
        return value
    try:
        data = json.loads(value or "[]")
        return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        return []


def conn_text(value: str | list[str]) -> str:
    return " + ".join(parse_connections(value)) or "Source only"


def save_upload(uploaded_file) -> str:
    if not uploaded_file:
        return ""
    suffix = Path(uploaded_file.name).suffix or ".png"
    filename = f"{uuid.uuid4().hex}{suffix}"
    target = UPLOAD_DIR / filename
    target.write_bytes(uploaded_file.getbuffer())
    return str(target.relative_to(BASE_DIR))


def media_path(path_or_url: str) -> str | None:
    if not path_or_url:
        return None
    if path_or_url.startswith(("http://", "https://")):
        return path_or_url
    path = BASE_DIR / path_or_url
    return str(path) if path.exists() else None


def to_csv(records: list[dict], headers: list[str]) -> str:
    buffer = StringIO()
    writer = csv.DictWriter(buffer, fieldnames=headers, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(records)
    return buffer.getvalue()


def app_css() -> None:
    st.markdown(
        """
        <style>
        :root {
          --ink:#10224a; --muted:#596171; --teal:#08788a; --plum:#6f2c8f;
          --saffron:#e59a28; --leaf:#16834f; --clay:#c6542c; --paper:#fff8ec;
        }
        .stApp {
          background:
            radial-gradient(circle at top left, rgba(229,154,40,.18), transparent 34rem),
            radial-gradient(circle at bottom right, rgba(8,120,138,.18), transparent 32rem),
            linear-gradient(135deg,#fff8ec 0%,#fffdf8 48%,#f3fbfb 100%);
          color:var(--ink);
        }
        .block-container { max-width:1180px; padding-top:1.2rem; }
        .eyebrow { color:var(--clay); font-size:.78rem; font-weight:800; text-transform:uppercase; margin:0 0 .35rem; }
        .hero-title { color:var(--ink); font-size:clamp(2.35rem,5.4vw,4.75rem); line-height:.98; font-weight:850; margin:0; }
        .lede { color:#25375c; font-size:1.06rem; line-height:1.45; margin:1rem 0; }
        .metric-card { border:1px solid rgba(16,34,74,.16); border-radius:8px; background:rgba(255,255,255,.62); padding:.65rem .85rem; font-weight:800; }
        .saved-shelf { border:1px solid rgba(229,154,40,.34); border-radius:8px; background:rgba(255,253,248,.72); padding:.85rem; margin:.7rem 0 1rem; }
        .chip { display:inline-block; border:1px solid rgba(16,34,74,.14); border-radius:999px; background:white; padding:.35rem .6rem; margin:.2rem .25rem .2rem 0; font-size:.84rem; font-weight:800; }
        .tag { display:inline-flex; height:28px; align-items:center; border-radius:999px; color:white; background:var(--teal); padding:0 .65rem; font-size:.76rem; font-weight:850; white-space:nowrap; }
        .tag.secondary { background:rgba(16,34,74,.08); color:var(--ink); }
        .small-muted { color:var(--muted); font-size:.88rem; }
        [data-testid="stVerticalBlockBorderWrapper"] { border-radius:8px; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero(image_name: str, title: str, subtitle: str, metrics: list[tuple[str, str]]) -> None:
    left, right = st.columns([0.9, 1.1])
    with left:
        st.image(str(ASSET_DIR / image_name), use_column_width=True)
    with right:
        st.markdown('<p class="eyebrow">AAPIN Presents</p>', unsafe_allow_html=True)
        st.markdown(f'<h1 class="hero-title">{title}</h1>', unsafe_allow_html=True)
        st.markdown(f'<p class="lede">{subtitle}</p>', unsafe_allow_html=True)
        metric_cols = st.columns(len(metrics))
        for col, (value, label) in zip(metric_cols, metrics):
            col.markdown(f'<div class="metric-card">{value}<br><span class="small-muted">{label}</span></div>', unsafe_allow_html=True)


def render_saved(title: str, empty: str, records: list[dict], saved_ids: set[str]) -> None:
    saved = [record for record in records if record["id"] in saved_ids]
    st.markdown('<div class="saved-shelf">', unsafe_allow_html=True)
    st.markdown(f'<p class="eyebrow">Saved by you</p><strong>{title}</strong>', unsafe_allow_html=True)
    if saved:
        st.markdown("".join(f'<span class="chip">{record["title"]}</span>' for record in saved), unsafe_allow_html=True)
    else:
        st.markdown(f'<p class="small-muted">{empty}</p>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


def init_state() -> None:
    st.session_state.setdefault("saved_ideas", set())
    st.session_state.setdefault("saved_showcase", set())
    st.session_state.setdefault("editing_showcase_id", None)


def idea_wall() -> None:
    ideas = rows("SELECT * FROM ideas ORDER BY votes DESC, created_at DESC")
    hero(
        "ai-community-ideas-wall.png",
        "AI for Community Idea Wall",
        "Share practical, culture-rooted ideas for how AI can help our communities learn, connect, preserve heritage, and support one another.",
        [(str(len(ideas)), "ideas"), (str(sum(item["votes"] for item in ideas)), "votes"), (str(len({item["category"] for item in ideas})), "impact areas")],
    )
    form_col, wall_col = st.columns([0.42, 0.58], gap="large")
    with form_col:
        st.subheader("Submit an idea")
        with st.form("idea_form", clear_on_submit=True):
            title = st.text_input("Idea title", max_chars=72, placeholder="Example: Heritage language story helper")
            description = st.text_area("Your idea", max_chars=340, placeholder="Describe the community need, who it helps, and what AI could do.")
            category = st.selectbox("Impact area", IDEA_CATEGORIES)
            author = st.text_input("Submitted by", max_chars=40, placeholder="Name, team, or anonymous")
            stage = st.radio("Stage", ["Spark", "Ready to test", "Needs partners"], horizontal=True)
            if st.form_submit_button("Add to wall", use_container_width=True):
                if not title or not description:
                    st.warning("Please add a title and idea description.")
                else:
                    execute(
                        "INSERT INTO ideas VALUES (:id, :title, :description, :category, :author, :stage, 0, :created_at)",
                        {
                            "id": uuid.uuid4().hex,
                            "title": title,
                            "description": description,
                            "category": category,
                            "author": author or "Anonymous",
                            "stage": stage,
                            "created_at": now_iso(),
                        },
                    )
                    st.rerun()
    with wall_col:
        st.subheader("Community ideas")
        filter_value = st.radio("Filter ideas", ["All", *IDEA_CATEGORIES], horizontal=True, label_visibility="collapsed")
        filtered = [item for item in ideas if filter_value == "All" or item["category"] == filter_value]
        filtered.sort(key=lambda item: (item["id"] in st.session_state.saved_ideas, item["votes"], item["created_at"]), reverse=True)
        render_saved("My saved ideas", "Tap Save on ideas you want to revisit.", ideas, st.session_state.saved_ideas)
        st.download_button("Export ideas CSV", to_csv(ideas, ["id", "title", "description", "category", "author", "stage", "votes", "created_at"]), "aapi-ai-idea-wall.csv", "text/csv")
        for item in filtered:
            with st.container(border=True):
                st.markdown(f'<span class="tag">{item["category"]}</span> <span class="tag secondary">{item["stage"]}</span>', unsafe_allow_html=True)
                st.markdown(f"### {item['title']}")
                st.write(item["description"])
                st.caption(f"Submitted by {item['author']}")
                c1, c2, c3 = st.columns(3)
                if c1.button(f"❤ {item['votes']} votes", key=f"vote-{item['id']}"):
                    execute("UPDATE ideas SET votes = votes + 1 WHERE id = ?", (item["id"],))
                    st.rerun()
                saved = item["id"] in st.session_state.saved_ideas
                if c2.button("Saved" if saved else "Save", key=f"save-idea-{item['id']}"):
                    st.session_state.saved_ideas.symmetric_difference_update({item["id"]})
                    st.rerun()
                if c3.button("Delete", key=f"delete-idea-{item['id']}"):
                    execute("DELETE FROM ideas WHERE id = ?", (item["id"],))
                    st.session_state.saved_ideas.discard(item["id"])
                    st.rerun()


def showcase_defaults(item: dict | None) -> dict:
    return {
        "title": item.get("title", "") if item else "",
        "source": item.get("source", "") if item else "",
        "category": item.get("category", "Story") if item else "Story",
        "heritage": item.get("heritage", "") if item else "",
        "origin_culture": item.get("origin_culture", "") if item else "",
        "author": item.get("author", "") if item else "",
        "webinar_consent": item.get("webinar_consent", "Yes") if item else "Yes",
        "ai_mode": item.get("ai_mode", "With AI") if item else "With AI",
        "status": item.get("status", "Needs AI Help") if item else "Needs AI Help",
        "connections": parse_connections(item.get("connections", "[]")) if item else ["Translate"],
        "ai_text": item.get("ai_text", "") if item else "",
        "speaking_guide": item.get("speaking_guide", "") if item else "",
        "resource": item.get("resource", "") if item else "",
    }


def upsert_showcase(item: dict) -> None:
    execute(
        """
        INSERT INTO showcase (
            id, title, category, heritage, origin_culture, author, webinar_consent,
            source, ai_mode, status, connections, original_ai_mode, original_status,
            original_connections, converted_from_needs_ai, converted_at, updated_at,
            ai_text, speaking_guide, resource, image_path, applause, created_at
        )
        VALUES (
            :id, :title, :category, :heritage, :origin_culture, :author, :webinar_consent,
            :source, :ai_mode, :status, :connections, :original_ai_mode, :original_status,
            :original_connections, :converted_from_needs_ai, :converted_at, :updated_at,
            :ai_text, :speaking_guide, :resource, :image_path, :applause, :created_at
        )
        ON CONFLICT(id) DO UPDATE SET
            title=excluded.title,
            category=excluded.category,
            heritage=excluded.heritage,
            origin_culture=excluded.origin_culture,
            author=excluded.author,
            webinar_consent=excluded.webinar_consent,
            source=excluded.source,
            ai_mode=excluded.ai_mode,
            status=excluded.status,
            connections=excluded.connections,
            converted_from_needs_ai=excluded.converted_from_needs_ai,
            converted_at=excluded.converted_at,
            updated_at=excluded.updated_at,
            ai_text=excluded.ai_text,
            speaking_guide=excluded.speaking_guide,
            resource=excluded.resource,
            image_path=excluded.image_path,
            applause=excluded.applause
        """,
        item,
    )


def showcase() -> None:
    items = rows("SELECT * FROM showcase ORDER BY applause DESC, created_at DESC")
    editing_id = st.session_state.editing_showcase_id
    editing_item = one("SELECT * FROM showcase WHERE id = ?", (editing_id,)) if editing_id else None
    defaults = showcase_defaults(editing_item)
    hero(
        "aapi-ai-showcase.png",
        "(AI) Heritage Showcase",
        "Members can share heritage source material, ask for AI help, upload their own AI-assisted results, or choose no AI for their submission.",
        [(str(len(items)), "submissions"), (str(sum(1 for item in items if item["ai_mode"] == "With AI")), "with AI path"), (str(sum(1 for item in items if item["image_path"] or media_path(item["resource"]))), "images")],
    )
    form_col, gallery_col = st.columns([0.42, 0.58], gap="large")
    with form_col:
        st.subheader("Edit submission" if editing_item else "Member submission")
        with st.form("showcase_form"):
            title = st.text_input("Title", value=defaults["title"], max_chars=78)
            source = st.text_area("Source sharing", value=defaults["source"], max_chars=620)
            category = st.selectbox("Submission type", SHOWCASE_CATEGORIES, index=SHOWCASE_CATEGORIES.index(defaults["category"]) if defaults["category"] in SHOWCASE_CATEGORIES else 0)
            heritage = st.text_input("Heritage focus", value=defaults["heritage"], max_chars=44)
            origin = st.text_input("Originated culture, country, or region", value=defaults["origin_culture"], max_chars=116, placeholder="Example: Vietnamese, Chinese, South Asian, Pacific Islander")
            st.caption("Use whatever you prefer: specific culture/country or broader region.")
            author = st.text_input("Member or team", value=defaults["author"], max_chars=42)
            webinar = st.selectbox("Heritage Month webinar sharing", ["Yes", "Maybe", "No"], index=["Yes", "Maybe", "No"].index(defaults["webinar_consent"]) if defaults["webinar_consent"] in ["Yes", "Maybe", "No"] else 0)
            ai_mode = st.radio("Submission mode", ["With AI", "No AI Please"], index=0 if defaults["ai_mode"] == "With AI" else 1, horizontal=True)
            status = "No AI Please"
            connections: list[str] = []
            ai_text = ""
            if ai_mode == "With AI":
                status = st.radio("With AI path", ["Needs AI Help", "AI-Assisted Result"], index=0 if defaults["status"] == "Needs AI Help" else 1)
                connections = st.multiselect("AI connection types", AI_CONNECTIONS, default=[x for x in defaults["connections"] if x in AI_CONNECTIONS] or ["Translate"])
                ai_text = st.text_area("AI text result", value=defaults["ai_text"], max_chars=820)
            else:
                st.info("Share the source in its own voice. Real photos, scanned recipes, family artifacts, or original artwork are welcome here.")
            speaking = st.text_area("How to speak it", value=defaults["speaking_guide"], max_chars=360)
            uploaded = st.file_uploader("Upload image", type=["png", "jpg", "jpeg", "webp"])
            resource = st.text_input("Image or document link", value=defaults["resource"])
            if st.form_submit_button("Update submission" if editing_item else "Add submission", use_container_width=True):
                if not title or not source:
                    st.warning("Please add a title and source sharing.")
                else:
                    timestamp = now_iso()
                    existing = editing_item or {}
                    current_id = existing.get("id", uuid.uuid4().hex)
                    original_status = existing.get("original_status", existing.get("status", status))
                    converted = int(bool(existing.get("converted_from_needs_ai") or (original_status == "Needs AI Help" and status == "AI-Assisted Result")))
                    image = save_upload(uploaded) if uploaded else existing.get("image_path", "")
                    item = {
                        "id": current_id,
                        "title": title,
                        "category": category,
                        "heritage": heritage or "Shared heritage",
                        "origin_culture": origin or "Not specified",
                        "author": author or "Anonymous",
                        "webinar_consent": webinar,
                        "source": source,
                        "ai_mode": ai_mode,
                        "status": status if ai_mode == "With AI" else "No AI Please",
                        "connections": json.dumps(connections if ai_mode == "With AI" else []),
                        "original_ai_mode": existing.get("original_ai_mode", existing.get("ai_mode", ai_mode)),
                        "original_status": original_status,
                        "original_connections": existing.get("original_connections", json.dumps(connections if ai_mode == "With AI" else [])),
                        "converted_from_needs_ai": converted,
                        "converted_at": existing.get("converted_at") or (timestamp if converted else ""),
                        "updated_at": timestamp if editing_item else "",
                        "ai_text": "" if ai_mode == "No AI Please" else ai_text or f"Requested AI help: {', '.join(connections or ['Translate'])}.",
                        "speaking_guide": speaking,
                        "resource": resource,
                        "image_path": image,
                        "applause": existing.get("applause", 0),
                        "created_at": existing.get("created_at", timestamp),
                    }
                    upsert_showcase(item)
                    st.session_state.editing_showcase_id = None
                    st.rerun()
        if editing_item and st.button("Cancel edit", use_container_width=True):
            st.session_state.editing_showcase_id = None
            st.rerun()
    with gallery_col:
        st.subheader("Member shares")
        filters = ["All", *SHOWCASE_STATUS, *AI_CONNECTIONS]
        filter_value = st.radio("Filter member shares", filters, horizontal=True, label_visibility="collapsed")
        filtered = [item for item in items if filter_value == "All" or item["status"] == filter_value or filter_value in parse_connections(item["connections"])]
        filtered.sort(key=lambda item: (item["id"] in st.session_state.saved_showcase, item["applause"], item["created_at"]), reverse=True)
        render_saved("My saved shares", "Tap Save on member shares you want to revisit.", items, st.session_state.saved_showcase)
        export_fields = [key for key in items[0].keys()] if items else []
        st.download_button("Export showcase CSV", to_csv(items, export_fields), "aapi-heritage-showcase.csv", "text/csv")
        for item in filtered:
            with st.container(border=True):
                st.markdown(f'<span class="tag">{STATUS_LABELS.get(item["status"], item["status"])}</span> <span class="tag secondary">{item["category"]}</span>', unsafe_allow_html=True)
                st.markdown(f"### {item['title']}")
                media = media_path(item["image_path"]) or media_path(item["resource"])
                if media:
                    st.image(media, use_column_width=True)
                if item["ai_text"]:
                    st.write(item["ai_text"])
                elif item["status"] == "No AI Please" and not media:
                    st.write("No-AI share: source preserved without AI transformation.")
                if item["speaking_guide"]:
                    st.info(f"How to speak it: {item['speaking_guide']}")
                with st.expander("Member source"):
                    st.write(item["source"])
                st.caption(f"{item['author']} · {item['origin_culture']}")
                st.caption(f"Connections: {conn_text(item['connections'])}")
                c1, c2, c3, c4 = st.columns(4)
                if c1.button(f"❤ {item['applause']} applause", key=f"applause-{item['id']}"):
                    execute("UPDATE showcase SET applause = applause + 1 WHERE id = ?", (item["id"],))
                    st.rerun()
                saved = item["id"] in st.session_state.saved_showcase
                if c2.button("Saved" if saved else "Save", key=f"save-showcase-{item['id']}"):
                    st.session_state.saved_showcase.symmetric_difference_update({item["id"]})
                    st.rerun()
                if c3.button("Edit", key=f"edit-{item['id']}"):
                    st.session_state.editing_showcase_id = item["id"]
                    st.rerun()
                if c4.button("Delete", key=f"delete-showcase-{item['id']}"):
                    execute("DELETE FROM showcase WHERE id = ?", (item["id"],))
                    st.session_state.saved_showcase.discard(item["id"])
                    st.rerun()


def main() -> None:
    st.set_page_config(page_title="AAPIN Heritage Showcase", page_icon="AI", layout="wide")
    ensure_dirs()
    init_db()
    init_state()
    app_css()
    page = st.sidebar.radio("AAPIN Presents", ["Heritage Showcase", "Idea Wall"])
    if page == "Heritage Showcase":
        showcase()
    else:
        idea_wall()


if __name__ == "__main__":
    main()
