import requests
import streamlit as st

# =============================
# CONFIG
# =============================
LOCAL_API_URL = "http://127.0.0.1:8000"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"

THEME_NAMES = [ "dark", "cyberpunk", "coffee", "forest"]

THEMES = {
    "white": {
        "bg": "#f4f6fa",
        "bg_secondary": "#ffffff",
        "text": "#0f172a",
        "muted": "#64748b",
        "card_bg": "#ffffff",
        "border": "rgba(15, 23, 42, 0.10)",
        "accent": "#2563eb",
        "accent_soft": "rgba(37, 99, 235, 0.11)",
        "accent_text": "#ffffff",
        "input_bg": "#eef2f7",
        "shadow": "0 10px 25px -5px rgba(15, 23, 42, 0.08)",
    },
    "dark": {
        "bg": "#070b14",
        "bg_secondary": "#0d1322",
        "text": "#f8fafc",
        "muted": "#94a3b8",
        "card_bg": "#11192d",
        "border": "rgba(148, 163, 184, 0.16)",
        "accent": "#38bdf8",
        "accent_soft": "rgba(56, 189, 248, 0.14)",
        "accent_text": "#03101a",
        "input_bg": "#17223b",
        "shadow": "0 14px 30px -8px rgba(0, 0, 0, 0.55)",
    },
    "cyberpunk": {
        "bg": "#070312",
        "bg_secondary": "#100624",
        "text": "#fdf4ff",
        "muted": "#d8b4fe",
        "card_bg": "#180a33",
        "border": "rgba(236, 72, 153, 0.35)",
        "accent": "#f43f5e",
        "accent_soft": "rgba(244, 63, 94, 0.18)",
        "accent_text": "#ffffff",
        "input_bg": "#220e47",
        "shadow": "0 12px 30px -6px rgba(236, 72, 153, 0.25)",
    },
    "coffee": {
        "bg": "#140e0b",
        "bg_secondary": "#1e1510",
        "text": "#f7efe6",
        "muted": "#cbb59d",
        "card_bg": "#261b15",
        "border": "rgba(217, 119, 6, 0.24)",
        "accent": "#f59e0b",
        "accent_soft": "rgba(245, 158, 11, 0.16)",
        "accent_text": "#140e0b",
        "input_bg": "#32241c",
        "shadow": "0 14px 28px -8px rgba(0, 0, 0, 0.5)",
    },
    "forest": {
        "bg": "#07110d",
        "bg_secondary": "#0c1c16",
        "text": "#ecfdf5",
        "muted": "#86efac",
        "card_bg": "#11261e",
        "border": "rgba(52, 211, 153, 0.22)",
        "accent": "#10b981",
        "accent_soft": "rgba(16, 185, 129, 0.16)",
        "accent_text": "#031610",
        "input_bg": "#173328",
        "shadow": "0 14px 28px -8px rgba(0, 0, 0, 0.5)",
    },
}

st.set_page_config(
    page_title="Narrative Movie Recommender",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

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
    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

header[data-testid="stHeader"] {{
    display: none !important;
}}
[data-testid="stSidebarCollapseButton"],
[data-testid="collapsedControl"] {{
    display: none !important;
}}
html, body, [class*="css"] {{
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}}
.stApp {{
    background-color: {t["bg"]};
    color: {t["text"]};
}}
section[data-testid="stSidebar"] {{
    visibility: visible !important;
    background-color: {t["bg_secondary"]} !important;
    border-right: 1px solid {t["border"]} !important;
}}
section[data-testid="stSidebar"] > div:first-child {{
    padding-top: 1.5rem;
}}
section[data-testid="stSidebar"] * {{
    color: {t["text"]};
}}
.block-container {{
    padding-top: 1.75rem;
    padding-bottom: 3.5rem;
    max-width: 1440px;
}}
h1, h2, h3, h4, p, label, .stMarkdown {{
    color: {t["text"]} !important;
}}
hr {{
    border-color: {t["border"]} !important;
    margin: 1.25rem 0 !important;
}}

/* Hero header */
.cinema-hero {{
    position: relative;
    background: linear-gradient(120deg, {t["card_bg"]} 0%, {t["bg_secondary"]} 55%, {t["accent_soft"]} 100%);
    border: 1px solid {t["border"]};
    border-radius: 22px;
    padding: 1.6rem 2rem;
    box-shadow: {t["shadow"]};
    margin-bottom: 1.35rem;
}}
.cinema-tag {{
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: {t["accent"]} !important;
    background: {t["accent_soft"]};
    padding: 0.25rem 0.65rem;
    border-radius: 999px;
    margin-bottom: 0.5rem;
}}
.cinema-title {{
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.15;
    margin: 0;
}}
.cinema-sub {{
    color: {t["muted"]} !important;
    font-size: 0.95rem;
    margin-top: 0.4rem;
}}

/* Section heading */
.section-bar {{
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin: 1.4rem 0 1rem 0;
}}
.section-bar::before {{
    content: "";
    width: 4px;
    height: 1.25rem;
    border-radius: 999px;
    background: {t["accent"]};
    display: inline-block;
}}
.section-bar h3 {{
    margin: 0;
    font-size: 1.2rem;
    font-weight: 700;
    letter-spacing: -0.02em;
}}

/* Poster card */
.poster-wrap {{
    position: relative;
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid {t["border"]};
    background: {t["card_bg"]};
    box-shadow: {t["shadow"]};
    transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
}}
.poster-wrap:hover {{
    transform: translateY(-5px);
    border-color: {t["accent"]};
}}
.poster-wrap img {{
    border-radius: 0 !important;
    display: block;
}}
.poster-fallback {{
    aspect-ratio: 2 / 3;
    display: flex;
    align-items: center;
    justify-content: center;
    background: {t["input_bg"]};
    color: {t["muted"]};
    font-size: 0.85rem;
}}
.card-caption {{
    padding: 0.55rem 0.2rem 0.25rem 0.2rem;
}}
.card-movie-title {{
    font-size: 0.88rem;
    font-weight: 600;
    line-height: 1.25;
    height: 2.2rem;
    overflow: hidden;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    color: {t["text"]};
    margin-bottom: 0.45rem;
}}

/* Details surface */
.glass-panel {{
    background: {t["card_bg"]};
    border: 1px solid {t["border"]};
    border-radius: 20px;
    padding: 1.5rem;
    box-shadow: {t["shadow"]};
}}
.pill {{
    display: inline-block;
    padding: 0.3rem 0.78rem;
    margin: 0.25rem 0.35rem 0.25rem 0;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    background: {t["accent_soft"]};
    color: {t["text"]};
    border: 1px solid {t["border"]};
}}

/* Inputs & buttons */
div[data-testid="stTextInput"] input {{
    background-color: {t["input_bg"]} !important;
    color: {t["text"]} !important;
    border: 1px solid {t["border"]} !important;
    border-radius: 14px !important;
    padding: 0.75rem 1rem !important;
    font-size: 0.96rem !important;
    box-shadow: {t["shadow"]} !important;
}}
div[data-testid="stTextInput"] input:focus {{
    border-color: {t["accent"]} !important;
}}
div[data-baseweb="select"] > div {{
    background-color: {t["input_bg"]} !important;
    color: {t["text"]} !important;
    border-color: {t["border"]} !important;
    border-radius: 12px !important;
}}
.stButton > button {{
    background-color: {t["accent"]} !important;
    color: {t["accent_text"]} !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 0.82rem !important;
    padding: 0.42rem 0.8rem !important;
    transition: transform 0.15s ease, filter 0.15s ease !important;
}}
.stButton > button:hover {{
    filter: brightness(1.06) !important;
    transform: translateY(-1px) !important;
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
        colset = st.columns(cols, gap="medium")
        for c in range(cols):
            if idx >= len(cards):
                break
            m = cards[idx]
            idx += 1

            tmdb_id = m.get("tmdb_id")
            title = m.get("title", "Untitled")
            poster = m.get("poster_url")

            with colset[c]:
                st.markdown("<div class='poster-wrap'>", unsafe_allow_html=True)
                if poster:
                    st.image(poster, width="stretch")
                else:
                    st.markdown(
                        "<div class='poster-fallback'>No Poster</div>",
                        unsafe_allow_html=True,
                    )
                st.markdown("</div>", unsafe_allow_html=True)

                st.markdown("<div class='card-caption'>", unsafe_allow_html=True)
                st.markdown(
                    f"<div class='card-movie-title' title='{title}'>{title}</div>",
                    unsafe_allow_html=True,
                )
                if st.button(
                    "Explore →",
                    key=f"{key_prefix}_{r}_{c}_{idx}_{tmdb_id}",
                    use_container_width=True,
                ):
                    if tmdb_id:
                        goto_details(tmdb_id)
                st.markdown("</div>", unsafe_allow_html=True)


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
    st.markdown("### 🎬 Narrative Studio")
    st.caption("Local Movie Discovery")
    if st.button("🏠 Home Feed", use_container_width=True):
        goto_home()

    st.divider()
    st.selectbox(
        "🎨 Theme",
        THEME_NAMES,
        key="theme",
        on_change=on_theme_change,
        format_func=lambda name: name.capitalize(),
    )

    st.divider()
    backend_url = (
        st.text_input("Local Backend API", value=LOCAL_API_URL).strip().rstrip("/")
    )
    active_api = backend_url or LOCAL_API_URL

    st.divider()
    st.markdown("**🏠 Home Feed**")
    home_category = st.selectbox(
        "Category",
        ["trending", "popular", "top_rated", "now_playing", "upcoming"],
        index=0,
        format_func=lambda c: c.replace("_", " ").title(),
    )
    grid_cols = st.slider("Grid columns", 4, 8, 6)

apply_theme(st.session_state.theme)

# =============================
# HERO HEADER
# =============================
st.markdown(
    """
<div class='cinema-hero'>
    <div class='cinema-tag'>Narrative Discovery</div>
    <h1 class='cinema-title'>Narrative Movie Recommender</h1>
    <div class='cinema-sub'>Search titles by keyword, inspect synopses &amp; backdrops, and compare TF-IDF storyline matches with genre picks.</div>
</div>
""",
    unsafe_allow_html=True,
)

# ==========================================================
# VIEW: HOME
# ==========================================================
if st.session_state.view == "home":
    typed = st.text_input(
        "Search movies",
        placeholder="🔍  Search by title: avenger, batman, dune, arrival...",
        label_visibility="collapsed",
    )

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
                st.markdown(
                    f"<div class='section-bar'><h3>Results for “{typed.strip()}”</h3></div>",
                    unsafe_allow_html=True,
                )
                poster_grid(cards, cols=grid_cols, key_prefix="search_results")

        st.stop()

    st.markdown(
        f"<div class='section-bar'><h3>{home_category.replace('_', ' ').title()} Movies</h3></div>",
        unsafe_allow_html=True,
    )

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

    top_l, top_r = st.columns([5, 1], vertical_alignment="center")
    with top_l:
        st.markdown(
            "<div class='section-bar'><h3>Movie Details</h3></div>",
            unsafe_allow_html=True,
        )
    with top_r:
        if st.button("← Home", use_container_width=True):
            goto_home()

    data, err = api_get_json(active_api, f"/movie/id/{tmdb_id}")
    if err or not data:
        st.error(f"Could not load details: {err or 'Unknown error'}")
        st.stop()

    if data.get("backdrop_url"):
        st.markdown("<div class='glass-panel' style='padding: 0.75rem; margin-bottom: 1.25rem;'>", unsafe_allow_html=True)
        st.image(data["backdrop_url"], width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    left, right = st.columns([1, 2.5], gap="large")

    with left:
        st.markdown("<div class='glass-panel' style='padding: 0.85rem;'>", unsafe_allow_html=True)
        if data.get("poster_url"):
            st.image(data["poster_url"], width="stretch")
        else:
            st.markdown(
                "<div class='poster-fallback'>No Poster</div>", unsafe_allow_html=True
            )
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown("<div class='glass-panel'>", unsafe_allow_html=True)
        st.markdown(
            f"<h2 style='margin:0 0 0.35rem 0; font-size:1.75rem; font-weight:800;'>{data.get('title', '')}</h2>",
            unsafe_allow_html=True,
        )
        release = data.get("release_date") or "Release date unavailable"
        st.markdown(
            f"<div class='cinema-sub' style='margin-top:0;'>📅 {release}</div>",
            unsafe_allow_html=True,
        )

        genre_list = [g["name"] for g in data.get("genres", []) if g.get("name")]
        if genre_list:
            pills_html = "".join([f"<span class='pill'>{g}</span>" for g in genre_list])
            st.markdown(
                f"<div style='margin-top:0.8rem;'>{pills_html}</div>",
                unsafe_allow_html=True,
            )

        st.divider()
        st.markdown(
            "<h4 style='margin:0 0 0.5rem 0; font-weight:700;'>Synopsis</h4>",
            unsafe_allow_html=True,
        )
        st.write(data.get("overview") or "No overview available.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.divider()
    st.markdown(
        "<div class='section-bar'><h3>Recommendations</h3></div>",
        unsafe_allow_html=True,
    )

    title = (data.get("title") or "").strip()
    if title:
        bundle, err2 = api_get_json(
            active_api,
            "/movie/search",
            params={"query": title, "tfidf_top_n": 12, "genre_limit": 12},
        )

        if not err2 and bundle:
            st.markdown(
                "<div class='section-bar'><h3>Similar Storylines (TF-IDF)</h3></div>",
                unsafe_allow_html=True,
            )
            poster_grid(
                to_cards_from_tfidf_items(bundle.get("tfidf_recommendations")),
                cols=grid_cols,
                key_prefix="details_tfidf",
            )

            st.markdown(
                "<div class='section-bar'><h3>More Like This (Genre)</h3></div>",
                unsafe_allow_html=True,
            )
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