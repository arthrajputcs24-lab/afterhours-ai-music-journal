
import streamlit as st
import secrets
import hashlib
import hmac
import time
from dotenv import load_dotenv

from src.spotify_client import SpotifyClient
from src.taste_profile import build_taste_profile
from src.review_engine import generate_review_pair

load_dotenv()

st.set_page_config(
    page_title="AFTERHOURS | The AI Music Journal",
    page_icon="🎧",
    layout="wide"
)

# =========================================================
# EDITORIAL DESIGN
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500;1,600&display=swap');

.stApp {
    background: #F5F3F0;
    color: #171717;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    display: none;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #171717 !important;
}

p, label {
    color: #55515A;
}

.brand {
    font-family: 'Playfair Display', serif;
    font-size: 44px;
    font-weight: 700;
    letter-spacing: -2px;
    color: #171717;
}

.brand-dot {
    color: #9873CB;
}

.tagline {
    color: #9873CB;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 4px;
    margin-top: -7px;
}

.top-rule {
    border-top: 1px solid #C9C5C0;
    margin: 22px 0;
}

.hero {
    text-align: center;
    padding: 45px 10px 48px 10px;
}

.hero-kicker {
    color: #9873CB;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 3px;
}

.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(44px, 6vw, 78px);
    line-height: 1.12;
    letter-spacing: -2px;
    color: #171717;
    margin: 20px 0;
}

.hero-title em {
    color: #9873CB;
}

.hero-description {
    max-width: 700px;
    margin: auto;
    color: #66616B;
    font-size: 16px;
    line-height: 1.8;
}

.section-kicker {
    color: #9873CB;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2.5px;
    margin-bottom: 12px;
}

.editorial-title {
    font-family: 'Playfair Display', serif;
    font-size: 36px;
    line-height: 1.2;
    color: #171717;
}

.editorial-card {
    background: #FFFFFF;
    border: 1px solid #E3DFDA;
    padding: 24px;
    border-radius: 3px;
    min-height: 170px;
}

.spotify-panel {
    background: #EAE3F1;
    border: 1px solid #D4C7E4;
    padding: 30px;
    border-radius: 3px;
}

.spotify-heading {
    font-family: 'Playfair Display', serif;
    font-size: 32px;
    line-height: 1.25;
    color: #171717;
}

.review-panel {
    background: #FFFFFF;
    border: 1px solid #E3DFDA;
    padding: 24px;
    border-radius: 3px;
    min-height: 120px;
}

.review-label {
    color: #9873CB;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
}

.track-heading {
    font-family: 'Playfair Display', serif;
    font-size: 27px;
    color: #171717;
}

.stButton > button {
    background: #FFFFFF !important;
    color: #171717 !important;
    border: 1px solid #D8D2CC !important;
    border-radius: 3px !important;
    font-weight: 700 !important;
    min-height: 75px;
    transition: 0.2s ease;
}

.stButton > button:hover {
    background: #EAE3F1 !important;
    color: #7045A5 !important;
    border-color: #9873CB !important;
}

.stButton > button[kind="primary"] {
    background: #EAE3F1 !important;
    color: #7045A5 !important;
    border: 1px solid #9873CB !important;
}

.st-key-spotify_connect button {
    background: #9873CB !important;
    color: #FFFFFF !important;
    border: 1px solid #9873CB !important;
    min-height: 60px !important;
    font-size: 15px !important;
}

.st-key-spotify_connect button:hover {
    background: #7045A5 !important;
    color: #FFFFFF !important;
}

.st-key-demo_button button {
    min-height: 45px !important;
}

.stTextInput input,
.stTextArea textarea {
    background: #FFFFFF !important;
    color: #171717 !important;
    border: 1px solid #D8D2CC !important;
    border-radius: 2px !important;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E3DFDA;
    border-radius: 3px;
    padding: 18px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# HEADER AND NAVIGATION
# =========================================================

if "page" not in st.session_state:
    st.session_state.page = "HOME"

st.markdown("""
<div class="brand">AFTERHOURS<span class="brand-dot">.</span></div>
<div class="tagline">THE AI MUSIC JOURNAL</div>
<div class="top-rule"></div>
""", unsafe_allow_html=True)

nav_items = [
    ("HOME", "Home", ":material/home:"),
    ("YOUR TASTE", "Your Taste", ":material/graphic_eq:"),
    ("REVIEWS", "Reviews", ":material/library_music:"),
    ("RESEARCH", "Research", ":material/science:")
]

nav_columns = st.columns(4, gap="small")

for i, (page, label, icon) in enumerate(nav_items):
    with nav_columns[i]:
        if st.button(
            label,
            icon=icon,
            key=f"page_{i}",
            type="primary" if st.session_state.page == page else "secondary",
            use_container_width=True
        ):
            st.session_state.page = page
            st.rerun()

st.markdown('<div class="top-rule"></div>', unsafe_allow_html=True)


# =========================================================
# DEMO DATA
# =========================================================

demo_data = {
    "top_artists": [
        "Radiohead",
        "Frank Ocean",
        "Kendrick Lamar",
        "The Weeknd",
        "Tame Impala"
    ],
    "top_tracks": [
        {"name": "Nights", "artist": "Frank Ocean"},
        {"name": "Weird Fishes/Arpeggi", "artist": "Radiohead"},
        {"name": "Money Trees", "artist": "Kendrick Lamar"},
        {"name": "The Less I Know the Better", "artist": "Tame Impala"}
    ],
    "recent_tracks": [
        {"name": "Nights", "artist": "Frank Ocean"},
        {"name": "No Surprises", "artist": "Radiohead"}
    ]
}

if "demo_mode" not in st.session_state:
    st.session_state.demo_mode = True

if "spotify_data" not in st.session_state:
    st.session_state.spotify_data = None

if st.session_state.demo_mode:
    spotify_data = demo_data
else:
    spotify_data = st.session_state.spotify_data

profile = (
    build_taste_profile(spotify_data)
    if spotify_data else None
)


# =========================================================
# SPOTIFY CONNECTION AND OAUTH
# =========================================================

if "spotify_token" not in st.session_state:
    st.session_state.spotify_token = None

if "spotify_auth_url" not in st.session_state:
    st.session_state.spotify_auth_url = None


def create_signed_state(client):
    """Create a short-lived OAuth state that survives Streamlit reruns."""
    payload = f"{int(time.time())}.{secrets.token_urlsafe(24)}"
    signature = hmac.new(
        client.client_secret.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()
    return f"{payload}.{signature}"


def verify_signed_state(client, state):
    """Verify OAuth state without relying on Streamlit session persistence."""
    try:
        timestamp_text, nonce, signature = state.split(".", 2)
        payload = f"{timestamp_text}.{nonce}"
        expected = hmac.new(
            client.client_secret.encode("utf-8"),
            payload.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(signature, expected):
            return False

        age = time.time() - int(timestamp_text)
        return 0 <= age <= 600
    except (AttributeError, TypeError, ValueError):
        return False


def start_spotify_login():
    try:
        client = SpotifyClient()

        if not client.is_configured():
            st.error("Spotify credentials are missing from .env.")
            return

        state = create_signed_state(client)
        st.session_state.spotify_auth_url = client.get_authorization_url(state)

    except Exception as exc:
        st.error(f"Could not start Spotify login: {exc}")


def switch_spotify_account():
    """Clear the current account from this app session and start a new login."""
    st.session_state.spotify_token = None
    st.session_state.spotify_data = None
    st.session_state.spotify_auth_url = None
    st.session_state.demo_mode = False
    st.session_state.pop("reviews", None)
    st.session_state.pop("review_target", None)
    start_spotify_login()


# Handle Spotify's redirect back to AFTERHOURS.
code = st.query_params.get("code")
returned_state = st.query_params.get("state")
spotify_error = st.query_params.get("error")

if spotify_error:
    st.error(f"Spotify authorization failed: {spotify_error}")
    st.query_params.clear()
    st.session_state.spotify_auth_url = None

elif code:
    try:
        client = SpotifyClient()

        if not client.is_configured():
            raise RuntimeError("Spotify credentials are missing from .env.")

        if not verify_signed_state(client, returned_state):
            raise ValueError(
                "Spotify login verification expired or failed. "
                "Please click Connect with Spotify and try again."
            )

        token = client.authenticate(code)
        data, token = client.get_listening_data(token)

        st.session_state.spotify_token = token
        st.session_state.spotify_data = data
        st.session_state.demo_mode = False
        st.session_state.spotify_auth_url = None

        st.query_params.clear()
        st.rerun()

    except Exception as exc:
        st.session_state.spotify_auth_url = None
        st.query_params.clear()
        st.error(f"Spotify connection failed: {exc}")


# =========================================================
# HOME PAGE
# =========================================================

if st.session_state.page == "HOME":

    st.markdown("""
    <div class="hero">
        <div class="hero-kicker">
            AN EXPERIMENT IN PERSONALIZED MUSIC CRITICISM
        </div>
        <div class="hero-title">
            Music is personal.<br>
            <em>Reviews should be too.</em>
        </div>
        <div class="hero-description">
            A new perspective on music criticism.
            Discover how your listening identity can shape
            the way music is understood, experienced and reviewed.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="top-rule"></div>', unsafe_allow_html=True)

    left, right = st.columns([1, 1], gap="large")

    with left:
        st.markdown(
            '<div class="section-kicker">START YOUR EXPERIENCE</div>',
            unsafe_allow_html=True
        )

        st.markdown("""
        <div class="spotify-heading">
            Your music tells a story.<br>
            Let's understand it.
        </div>
        """, unsafe_allow_html=True)

        st.write(
            "Connect your Spotify account to explore your top artists, "
            "listening habits and musical preferences. "
            "Your taste becomes the foundation for personalised reviews."
        )

        if not st.session_state.demo_mode and spotify_data:
            account_name = spotify_data.get("display_name", "Spotify user")
            st.success(f"Connected to Spotify as {account_name}")
            st.caption("Your listening profile is loaded from this Spotify account.")
            st.button(
                "SWITCH SPOTIFY ACCOUNT",
                icon=":material/swap_horiz:",
                use_container_width=True,
                on_click=switch_spotify_account
            )
        else:
            with st.container(key="spotify_connect"):
                if st.session_state.spotify_auth_url:
                    st.link_button(
                        "CONTINUE TO SPOTIFY",
                        st.session_state.spotify_auth_url,
                        use_container_width=True
                    )
                else:
                    st.button(
                        "CONNECT WITH SPOTIFY",
                        icon=":material/music_note:",
                        use_container_width=True,
                        on_click=start_spotify_login
                    )

        with st.container(key="demo_button"):
            if st.button(
                "EXPLORE USING DEMO DATA",
                use_container_width=True
            ):
                st.session_state.demo_mode = True
                st.session_state.spotify_data = None
                st.rerun()

    with right:
        st.markdown("""
        <div class="spotify-panel">
            <div class="section-kicker">YOUR MUSICAL IDENTITY</div>
            <div class="spotify-heading">
                A profile shaped by what you listen to.
            </div>
            <p>
                Your favourite artists. Your most-played tracks.
                The sounds and styles you keep coming back to.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.image(
            "https://images.unsplash.com/photo-1516280440614-37939bbacd81?w=900",
            use_container_width=True
        )

    st.markdown('<div class="top-rule"></div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="section-kicker">THE AFTERHOURS APPROACH</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="editorial-title">Beyond the generic music review.</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="editorial-card">
            <div class="section-kicker">01 / LISTEN</div>
            <h3>Understand your taste</h3>
            <p>Explore your listening habits and the artists that shape your musical identity.</p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="editorial-card">
            <div class="section-kicker">02 / ANALYSE</div>
            <h3>Find your perspective</h3>
            <p>Use your listening profile to provide context for music criticism.</p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="editorial-card">
            <div class="section-kicker">03 / REVIEW</div>
            <h3>Read something personal</h3>
            <p>Compare a general music review with one informed by your musical preferences.</p>
        </div>
        """, unsafe_allow_html=True)


# =========================================================
# YOUR TASTE PAGE
# =========================================================

elif st.session_state.page == "YOUR TASTE":

    st.markdown(
        '<div class="section-kicker">YOUR MUSICAL IDENTITY</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="editorial-title">Your Taste</div>',
        unsafe_allow_html=True
    )

    if profile:

        st.write(profile["summary"])
        st.markdown('<div class="top-rule"></div>', unsafe_allow_html=True)

        st.markdown("### Artists you return to")

        cols = st.columns(3)

        for i, artist in enumerate(profile["top_artists"]):
            with cols[i % 3]:
                st.markdown(f"""
                <div class="editorial-card">
                    <div class="section-kicker">ARTIST {i + 1:02}</div>
                    <div class="track-heading">{artist}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("### Your top tracks")

        for track in spotify_data.get("top_tracks", []):
            st.markdown(f"""
            <div class="editorial-card">
                <div class="track-heading">{track["name"]}</div>
                <p>{track["artist"]}</p>
            </div>
            """, unsafe_allow_html=True)

        with st.expander("Listening signals"):
            st.write(profile["signals"])

        with st.expander("Recently played"):
            st.write(spotify_data.get("recent_tracks", []))

    else:
        st.info("Connect Spotify to build your taste profile.")


# =========================================================
# REVIEWS PAGE
# =========================================================

elif st.session_state.page == "REVIEWS":

    st.markdown(
        '<div class="section-kicker">PERSONALIZED MUSIC CRITICISM</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="editorial-title">The Review Room</div>',
        unsafe_allow_html=True
    )

    st.write("One song. Two perspectives. Discover what personalization changes.")

    if profile:

        track_names = [
            f'{t["name"]} — {t["artist"]}'
            for t in spotify_data.get("top_tracks", [])
        ]

        selected = (
            st.selectbox("Choose a track", track_names)
            if track_names else ""
        )

        default_track = selected.split(" — ", 1) if selected else ["", ""]

        track_name = st.text_input("Track name", value=default_track[0])
        artist_name = st.text_input("Artist", value=default_track[1])

        user_feedback = st.text_area(
            "What should the review understand about your taste?",
            placeholder="I love atmospheric production and emotionally complex lyrics."
        )

        if st.button(
            "GENERATE BOTH REVIEWS",
            use_container_width=True
        ):

            if not track_name.strip() or not artist_name.strip():
                st.warning("Enter both a track name and an artist.")

            else:
                with st.spinner("Writing your reviews..."):
                    try:
                        reviews = generate_review_pair(
                            track_name.strip(),
                            artist_name.strip(),
                            profile,
                            user_feedback
                        )

                        st.session_state["reviews"] = reviews
                        st.session_state["review_target"] = (
                            f"{track_name} — {artist_name}"
                        )

                    except Exception as exc:
                        st.error(f"Review generation failed: {exc}")

        if "reviews" in st.session_state:

            st.markdown('<div class="top-rule"></div>', unsafe_allow_html=True)

            st.markdown(
                f'<div class="editorial-title">'
                f'{st.session_state["review_target"]}</div>',
                unsafe_allow_html=True
            )

            a, b = st.columns(2)

            with a:
                st.markdown("""
                <div class="review-panel">
                    <div class="review-label">01 / GENERAL PERSPECTIVE</div>
                    <h3>Standard Review</h3>
                </div>
                """, unsafe_allow_html=True)

                st.write(st.session_state["reviews"]["standard"])

            with b:
                st.markdown("""
                <div class="review-panel">
                    <div class="review-label">02 / PERSONAL PERSPECTIVE</div>
                    <h3>Personalized Review</h3>
                </div>
                """, unsafe_allow_html=True)

                st.write(st.session_state["reviews"]["personalized"])

            st.markdown('<div class="top-rule"></div>', unsafe_allow_html=True)

            st.markdown("### Your evaluation")

            c1, c2 = st.columns(2)

            with c1:
                standard_rating = st.slider(
                    "Standard review",
                    1, 5, 3,
                    key="standard_rating"
                )

            with c2:
                personal_rating = st.slider(
                    "Personalized review",
                    1, 5, 3,
                    key="personal_rating"
                )

            note = st.text_area(
                "Why did you give these ratings?",
                key="evaluation_note"
            )

            if st.button("SAVE EVALUATION"):

                st.session_state["last_evaluation"] = {
                    "track": st.session_state["review_target"],
                    "standard_rating": standard_rating,
                    "personalized_rating": personal_rating,
                    "note": note
                }

                st.success("Evaluation saved for this session.")

    else:
        st.info("Connect Spotify or use demo data to generate reviews.")


# =========================================================
# RESEARCH PAGE
# =========================================================

elif st.session_state.page == "RESEARCH":

    st.markdown(
        '<div class="section-kicker">EXPERIMENTAL EVALUATION</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="editorial-title">Research & Evaluation</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    ### Can AI understand musical taste?

    This project investigates whether listener-informed AI reviews
    provide greater relevance and perceived usefulness than
    generic AI-generated reviews.
    """)

    st.markdown('<div class="top-rule"></div>', unsafe_allow_html=True)

    st.markdown("### Our experiment")

    st.markdown("""
    1. Generate a standard AI review.
    2. Generate a personalised review using a listener profile.
    3. Ask the listener to rate both reviews.
    4. Compare perceived relevance and usefulness.
    """)

    if "last_evaluation" in st.session_state:

        result = st.session_state["last_evaluation"]

        a, b = st.columns(2)

        with a:
            st.metric(
                "Standard review",
                f'{result["standard_rating"]}/5'
            )

        with b:
            st.metric(
                "Personalized review",
                f'{result["personalized_rating"]}/5'
            )

        st.write(result["track"])
        st.write(result["note"])

    else:
        st.info("No evaluations recorded yet.")


# =========================================================
# FOOTER
# =========================================================

st.markdown('<div class="top-rule"></div>', unsafe_allow_html=True)

st.markdown("""
<div style="text-align:center;padding:30px 0;">
    <div style="font-family:'Playfair Display',serif;
                font-size:30px;color:#171717;">
        AFTERHOURS<span style="color:#9873CB;">.</span>
    </div>
    <div style="font-size:10px;letter-spacing:3px;
                color:#9873CB;margin-top:5px;">
        THE AI MUSIC JOURNAL
    </div>
    <div style="font-size:12px;color:#777;margin-top:14px;">
        An experiment in AI, listening identity and music criticism.
    </div>
</div>
""", unsafe_allow_html=True)
