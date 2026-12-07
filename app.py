import os
import requests
import streamlit as st

# =============================
# CONFIG
# =============================
API_BASE = os.getenv("API_BASE_URL", "https://movie-rec-466x.onrender.com").rstrip("/")
TMDB_IMG = "https://image.tmdb.org/t/p/w500"

THEME_NAMES = ["white", "dark", "cyberpunk", "coffee", "forest"]

THEMES = {
    "white": {
        "bg": "#ffffff",
        "bg_secondary": "#f8fafc",
        "text": "#0f172a",
        "muted": "#64748b",
        "card_bg": "rgba(255, 255, 255, 0.92)",
        "border": "rgba(15, 23, 42, 0.14)",
        "accent": "#2563eb",
        "accent_text": "#ffffff",
        "input_bg": "#f1f5f9",
    },
    "dark": {
        "bg": "#0b0f19",
        "bg_secondary": "#111827",
        "text": "#f8fafc",
        "muted": "#94a3b8",
        "card_bg": "rgba(17, 24, 39, 0.92)",
        "border": "rgba(248, 250, 252, 0.14)",
        "accent": "#38bdf8",
        "accent_text": "#061018",
        "input_bg": "#1e293b",
    },
    "cyberpunk": {
        "bg": "#090614",
        "bg_secondary": "#140b29",
        "text": "#f5f3ff",
        "muted": "#c084fc",
        "card_bg": "rgba(24, 12, 48, 0.92)",
        "border": "rgba(236, 72, 153, 0.45)",
        "accent": "#ec4899",
        "accent_text": "#ffffff",
        "input_bg": "#1e1038",
    },
    "coffee": {
        "bg": "#1b1410",
        "bg_secondary": "#261c16",
        "text": "#f5ebe0",
        "muted": "#c7b299",
        "card_bg": "rgba(42, 31, 24, 0.92)",
        "border": "rgba(214, 175, 138, 0.24)",
        "accent": "#d97706",
        "accent_text": "#1b1410",
        "input_bg": "#32251d",
    },
    "forest": {
        "bg": "#0d1a14",
        "bg_secondary": "#14261e",
        "text": "#ecfdf5",
        "muted": "#86efac",
        "card_bg": "rgba(20, 40, 31, 0.92)",
        "border": "rgba(74, 222, 128, 0.24)",
        "accent": "#22c55e",
        "accent_text": "#052e16",
        "input_bg": "#1a3328",
    },
}

st.set_page_config(page_title="Narrative Movie Recommender", page_icon="🎬", layout="wide")

# =============================
# STATE + ROUTING
# =============================
if "view" not in st.session_state:
    st.session_state.view = "home"
if "selected_tmdb_id" not in st.session_state:
    st.session_state.selected_tmdb_id = None

qp_theme = st.query_params.get("theme")
if "theme" not in st.session_state:
    st.session_state.theme = qp_theme if qp_theme in THEMES else "dark"

qp_view = st.query_params.get("view")
qp_id = st.query_params.get("id")
if qp_view in ("home", "details"):
    st.session_state.view = qp_view
if qp_id:
    try:
        st.session_state.selected_tmdb_id = int(qp_id)
        st.session_state.view = "details"
    except (ValueError, TypeError):
        pass


def sync_query_params():
    st.query_params["view"] = st.session_state.view
    st.query_params["theme"] = st.session_state.theme
    if st.session_state.view == "details" and st.session_state.selected_tmdb_id:
        st.query_params["id"] = str(int(st.session_state.selected_tmdb_id))
    elif "id" in st.query_params:
        del st.query_params["id"]


def on_theme_change():
    st.query_params["theme"] = st.session_state.theme


def goto_home():
    st.session_state.view = "home"
    sync_query_params()
    st.rerun()


def goto_details(tmdb_id: int):
    st.session_state.view = "details"
    st.session_state.selected_tmdb_id = int(tmdb_id)
    sync_query_params()
    st.rerun()


def apply_theme(theme_name: str):
    t = THEMES.get(theme_name, THEMES["dark"])
    cyber_glow = (
        "box-shadow: 0 0 14px rgba(236, 72, 153, 0.25);"
        if theme_name == "cyberpunk"
        else ""
    )
    st.markdown(
        f"""
<style>
.stApp {{
    background-color: {t["bg"]};
    color: {t["text"]};
}}
section[data-testid="stSidebar"] {{
    background-color: {t["bg_secondary"]};
    border-right: 1px solid {t["border"]};
}}
section[data-testid="stSidebar"] * {{
    color: {t["text"]};
}}
.block-container {{
    padding-top: 1rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}}
h1, h2, h3, h4, p, label, .stMarkdown {{
    color: {t["text"]} !important;
}}
.small-muted {{
    color: {t["muted"]} !important;
    font-size: 0.92rem;
}}
.movie-title {{
    font-size: 0.9rem;
    line-height: 1.15rem;
    height: 2.3rem;
    overflow: hidden;
    color: {t["text"]};
    margin-top: 0.25rem;
}}
.card {{
    border: 1px solid {t["border"]};
    border-radius: 16px;
    padding: 16px;
    background: {t["card_bg"]};
    {cyber_glow}
}}
div[data-testid="stTextInput"] input {{
    background-color: {t["input_bg"]} !important;
    color: {t["text"]} !important;
    border: 1px solid {t["border"]} !important;
    border-radius: 10px !important;
}}
div[data-baseweb="select"] > div {{
    background-color: {t["input_bg"]} !important;
    color: {t["text"]} !important;
    border-color: {t["border"]} !important;
}}
.stButton > button {{
    background-color: {t["accent"]} !important;
    color: {t["accent_text"]} !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}}
.stButton > button:hover {{
    opacity: 0.9;
}}
</style>
""",
        unsafe_allow_html=True,
    )


# =============================
# API HELPERS
# =============================
@st.cache_data(ttl=30)
def api_get_json(base_url: str, path: str, params: dict | None = None):
    try:
        r = requests.get(f"{base_url}{path}", params=params, timeout=25)
        if r.status_code >= 400:
            return None, f"HTTP {r.status_code}: {r.text[:300]}"
        return r.json(), None
    except Exception as e:
        return None, f"Request failed: {e}"


def poster_grid(cards, cols=6, key_prefix="grid"):
    if not cards:
        st.info("No movies to show.")
        return

    rows = (len(cards) + cols - 1) // cols
    idx = 0
    for r in range(rows):
        colset = st.columns(cols)
        for c in range(cols):
            if idx >= len(cards):
                break
            m = cards[idx]
            idx += 1

            tmdb_id = m.get("tmdb_id")
            title = m.get("title", "Untitled")
            poster = m.get("poster_url")

            with colset[c]:
                if poster:
                    st.image(poster, width="stretch")
                else:
                    st.write("🖼️ No poster")

                if st.button("Open", key=f"{key_prefix}_{r}_{c}_{idx}_{tmdb_id}"):
                    if tmdb_id:
                        goto_details(tmdb_id)

                st.markdown(
                    f"<div class='movie-title'>{title}</div>", unsafe_allow_html=True
                )


def to_cards_from_tfidf_items(tfidf_items):
    cards = []
    for x in tfidf_items or []:
        tmdb = x.get("tmdb") or {}
        if tmdb.get("tmdb_id"):
            cards.append(
                {
                    "tmdb_id": tmdb["tmdb_id"],
                    "title": tmdb.get("title") or x.get("title") or "Untitled",
                    "poster_url": tmdb.get("poster_url"),
                }
            )
    return cards


def parse_tmdb_search_to_cards(data, keyword: str, limit: int = 24):
    keyword_l = keyword.strip().lower()

    if isinstance(data, dict) and "results" in data:
        raw = data.get("results") or []
        raw_items = []
        for m in raw:
            title = (m.get("title") or "").strip()
            tmdb_id = m.get("id")
            poster_path = m.get("poster_path")
            if not title or not tmdb_id:
                continue
            raw_items.append(
                {
                    "tmdb_id": int(tmdb_id),
                    "title": title,
                    "poster_url": f"{TMDB_IMG}{poster_path}" if poster_path else None,
                }
            )
    elif isinstance(data, list):
        raw_items = []
        for m in data:
            tmdb_id = m.get("tmdb_id") or m.get("id")
            title = (m.get("title") or "").strip()
            poster_url = m.get("poster_url")
            if not title or not tmdb_id:
                continue
            raw_items.append(
                {
                    "tmdb_id": int(tmdb_id),
                    "title": title,
                    "poster_url": poster_url,
                }
            )
    else:
        return []

    matched = [x for x in raw_items if keyword_l in x["title"].lower()]
    final_list = matched if matched else raw_items

    return [
        {"tmdb_id": x["tmdb_id"], "title": x["title"], "poster_url": x["poster_url"]}
        for x in final_list[:limit]
    ]


# =============================
# SIDEBAR
# =============================
with st.sidebar:
    st.markdown("## 🎬 Menu")
    if st.button("🏠 Home"):
        goto_home()

    st.markdown("---")
    st.selectbox(
        "🎨 Theme",
        THEME_NAMES,
        key="theme",
        on_change=on_theme_change,
        format_func=lambda name: name.capitalize(),
    )

    st.markdown("---")
    backend_choice = st.radio(
        "Backend API",
        ["Render (Cloud)", "Local (127.0.0.1:8000)"],
        index=0 if "onrender.com" in API_BASE else 1,
    )
    active_api = (
        "https://movie-rec-466x.onrender.com"
        if backend_choice == "Render (Cloud)"
        else "http://127.0.0.1:8000"
    )

    st.markdown("---")
    st.markdown("### 🏠 Home Feed (only home)")
    home_category = st.selectbox(
        "Category",
        ["trending", "popular", "top_rated", "now_playing", "upcoming"],
        index=0,
    )
    grid_cols = st.slider("Grid columns", 4, 8, 6)

apply_theme(st.session_state.theme)

# =============================
# HEADER
# =============================
st.title("🎬 Narrative Movie Recommender")
st.markdown(
    "<div class='small-muted'>Search by keyword → open movie → details + recommendations</div>",
    unsafe_allow_html=True,
)
st.divider()

# ==========================================================
# VIEW: HOME
# ==========================================================
if st.session_state.view == "home":
    typed = st.text_input(
        "Search by movie title (keyword)",
        placeholder="Type: avenger, batman, love...",
    )

    st.divider()

    if typed.strip():
        if len(typed.strip()) < 2:
            st.caption("Type at least 2 characters to search.")
        else:
            data, err = api_get_json(
                active_api, "/tmdb/search", params={"query": typed.strip()}
            )

            if err or data is None:
                st.error(f"Search failed: {err}")
            else:
                cards = parse_tmdb_search_to_cards(data, typed.strip(), limit=24)
                st.markdown("### Results")
                poster_grid(cards, cols=grid_cols, key_prefix="search_results")

        st.stop()

    st.markdown(f"### 🏠 Home — {home_category.replace('_', ' ').title()}")

    home_cards, err = api_get_json(
        active_api, "/home", params={"category": home_category, "limit": 24}
    )
    if err or not home_cards:
        st.error(f"Home feed failed: {err or 'Unknown error'}")
        st.stop()

    poster_grid(home_cards, cols=grid_cols, key_prefix="home_feed")

# ==========================================================
# VIEW: DETAILS
# ==========================================================
elif st.session_state.view == "details":
    tmdb_id = st.session_state.selected_tmdb_id
    if not tmdb_id:
        st.warning("No movie selected.")
        if st.button("← Back to Home"):
            goto_home()
        st.stop()

    a, b = st.columns([3, 1])
    with a:
        st.markdown("### 📄 Movie Details")
    with b:
        if st.button("← Back to Home"):
            goto_home()

    data, err = api_get_json(active_api, f"/movie/id/{tmdb_id}")
    if err or not data:
        st.error(f"Could not load details: {err or 'Unknown error'}")
        st.stop()

    left, right = st.columns([1, 2.4], gap="large")

    with left:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        if data.get("poster_url"):
            st.image(data["poster_url"], width="stretch")
        else:
            st.write("🖼️ No poster")
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown(f"## {data.get('title', '')}")
        release = data.get("release_date") or "-"
        genres = ", ".join([g["name"] for g in data.get("genres", [])]) or "-"
        st.markdown(
            f"<div class='small-muted'>Release: {release}</div>", unsafe_allow_html=True
        )
        st.markdown(
            f"<div class='small-muted'>Genres: {genres}</div>", unsafe_allow_html=True
        )
        st.markdown("---")
        st.markdown("### Overview")
        st.write(data.get("overview") or "No overview available.")
        st.markdown("</div>", unsafe_allow_html=True)

    if data.get("backdrop_url"):
        st.markdown("#### Backdrop")
        st.image(data["backdrop_url"], width="stretch")

    st.divider()
    st.markdown("### ✅ Recommendations")

    title = (data.get("title") or "").strip()
    if title:
        bundle, err2 = api_get_json(
            active_api,
            "/movie/search",
            params={"query": title, "tfidf_top_n": 12, "genre_limit": 12},
        )

        if not err2 and bundle:
            st.markdown("#### 🔎 Similar Movies (TF-IDF)")
            poster_grid(
                to_cards_from_tfidf_items(bundle.get("tfidf_recommendations")),
                cols=grid_cols,
                key_prefix="details_tfidf",
            )

            st.markdown("#### 🎭 More Like This (Genre)")
            poster_grid(
                bundle.get("genre_recommendations", []),
                cols=grid_cols,
                key_prefix="details_genre",
            )
        else:
            st.info("Showing Genre recommendations (fallback).")
            genre_only, err3 = api_get_json(
                active_api, "/recommend/genre", params={"tmdb_id": tmdb_id, "limit": 18}
            )
            if not err3 and genre_only:
                poster_grid(
                    genre_only, cols=grid_cols, key_prefix="details_genre_fallback"
                )
            else:
                st.warning("No recommendations available right now.")
    else:
        st.warning("No title available to compute recommendations.")




#   .\.venv\Scripts\python.exe -m streamlit run .\app.py