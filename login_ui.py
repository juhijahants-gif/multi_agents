"""
Login / Sign-up screen for ResearchPilot AI.

Renders the gold/green themed auth screen (matching the design brief) and
handles email+password auth against Firebase (via auth.py). On success it
sets st.session_state["user"], which app.py checks before showing the app.

Social login icons (Google / Facebook / Instagram / X) are shown for visual
parity with the design. Only email/password is wired to a real backend here
- real OAuth popups need a redirect flow + provider app credentials, which
is a separate piece of setup (happy to wire once you have those app IDs).
"""

import base64
from pathlib import Path

import streamlit as st
from auth import sign_up, sign_in, send_password_reset, AuthError

ASSETS_DIR = Path(__file__).parent / "assets"


@st.cache_data
def _robot_image_b64() -> str:
    img_path = ASSETS_DIR / "robot.jpg"
    if not img_path.exists():
        return ""
    return base64.b64encode(img_path.read_bytes()).decode()

SOCIAL_ICONS = {
    "Google": """<svg viewBox="0 0 24 24" width="20" height="20"><path fill="#4285F4" d="M23.52 12.27c0-.85-.08-1.66-.22-2.45H12v4.63h6.47c-.28 1.5-1.13 2.77-2.4 3.62v3h3.88c2.27-2.09 3.57-5.17 3.57-8.8z"/><path fill="#34A853" d="M12 24c3.24 0 5.96-1.07 7.95-2.9l-3.88-3c-1.08.72-2.45 1.15-4.07 1.15-3.13 0-5.78-2.11-6.73-4.95H1.27v3.1C3.25 21.3 7.31 24 12 24z"/><path fill="#FBBC05" d="M5.27 14.3c-.24-.72-.38-1.49-.38-2.3s.14-1.58.38-2.3v-3.1H1.27A11.96 11.96 0 0 0 0 12c0 1.93.46 3.76 1.27 5.4l4-3.1z"/><path fill="#EA4335" d="M12 4.77c1.76 0 3.34.6 4.58 1.79l3.44-3.44C17.95 1.19 15.24 0 12 0 7.31 0 3.25 2.7 1.27 6.6l4 3.1c.95-2.84 3.6-4.93 6.73-4.93z"/></svg>""",
    "Facebook": """<svg viewBox="0 0 24 24" width="20" height="20"><path fill="#1877F2" d="M24 12.07C24 5.4 18.63 0 12 0S0 5.4 0 12.07C0 18.1 4.39 23.1 10.13 24v-8.44H7.08v-3.49h3.05V9.41c0-3.02 1.79-4.69 4.53-4.69 1.31 0 2.68.24 2.68.24v2.97h-1.51c-1.49 0-1.95.93-1.95 1.89v2.25h3.32l-.53 3.49h-2.79V24C19.61 23.1 24 18.1 24 12.07z"/></svg>""",
    "Instagram": """<svg viewBox="0 0 24 24" width="20" height="20"><defs><radialGradient id="ig" cx="30%" cy="107%" r="150%"><stop offset="0%" stop-color="#fdf497"/><stop offset="10%" stop-color="#fdf497"/><stop offset="30%" stop-color="#fd5949"/><stop offset="60%" stop-color="#d6249f"/><stop offset="90%" stop-color="#285AEB"/></radialGradient></defs><rect width="24" height="24" rx="6" fill="url(#ig)"/><path fill="#fff" d="M12 7.2a4.8 4.8 0 1 0 0 9.6 4.8 4.8 0 0 0 0-9.6zm0 7.9a3.1 3.1 0 1 1 0-6.2 3.1 3.1 0 0 1 0 6.2zM17.9 7a1.1 1.1 0 1 1-2.2 0 1.1 1.1 0 0 1 2.2 0z"/></svg>""",
    "X": """<svg viewBox="0 0 24 24" width="20" height="20"><rect width="24" height="24" rx="5" fill="#000"/><path fill="#fff" d="M18.24 4H20.5l-6.3 7.2 7.6 9.8h-5.78l-4.53-5.93L6.2 21H4l6.74-7.7L3.4 4h5.93l4.1 5.4L18.24 4zm-1.03 15.2h1.25L8.85 5.72H7.5l9.71 13.48z"/></svg>""",
}

LOGIN_CSS = """
<style>
.auth-wrap {
    max-width: 460px;
    margin: 20px auto 10px auto;
    padding: 36px 34px;
    border-radius: 20px;
    background: rgba(0, 0, 0, 0.55);
    border: 1px solid #2a2a10;
}
.auth-logo {
    width: 40px; height: 40px; border-radius: 10px;
    background: linear-gradient(45deg, #ff4d4d, #00ffcc);
    display: flex; align-items: center; justify-content: center;
    font-weight: bold; color: #000; margin-bottom: 14px;
}
.auth-title { font-size: 26px; font-weight: 700; color: #fff; margin-bottom: 4px; }
.auth-sub { color: #aaa; font-size: 14px; margin-bottom: 18px; }
.auth-divider { text-align: center; color: #666; margin: 18px 0 10px 0; font-size: 13px; }
.social-row { display: flex; gap: 10px; justify-content: center; margin-top: 6px; }
.social-icon {
    width: 44px; height: 44px; border-radius: 10px;
    border: 1px solid #333; display: flex; align-items: center; justify-content: center;
    background: transparent;
}
.social-note { color: #666; font-size: 12px; text-align: center; margin-top: 10px; }
div[data-testid="stForm"] button[kind="primaryFormSubmit"] {
    background: linear-gradient(90deg, #ffd700, #7fff00) !important;
    color: #000 !important;
    font-weight: 700 !important;
    border: none !important;
}
.right-panel {
    width: 100%;
    min-height: 520px;
    border-radius: 20px;
    background-size: cover;
    background-position: center;
    position: relative;
    overflow: hidden;
}
.right-panel .overlay {
    position: absolute;
    bottom: 20px;
    left: 20px;
    right: 20px;
    backdrop-filter: blur(10px);
    background: rgba(0,0,0,0.45);
    padding: 22px;
    border-radius: 15px;
}
.right-panel .overlay h2 {
    font-size: 24px;
    color: #fff;
    margin-bottom: 8px;
}
.right-panel .overlay p {
    color: #ddd;
    font-size: 14px;
    margin: 0;
}
@media (max-width: 900px) {
    .right-panel { min-height: 260px; margin-top: 20px; }
}
</style>
"""


def _social_row():
    icons_html = "".join(
        f'<div class="social-icon" title="{name}">{svg}</div>'
        for name, svg in SOCIAL_ICONS.items()
    )
    st.markdown(f'<div class="social-row">{icons_html}</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="social-note">Social sign-in needs OAuth app credentials '
        '(Google/Facebook/etc.) — ask and I\'ll wire it up.</div>',
        unsafe_allow_html=True,
    )


def render_login():
    """Renders the auth screen. Returns True once a user is logged in."""

    st.markdown(LOGIN_CSS, unsafe_allow_html=True)

    if "auth_mode" not in st.session_state:
        st.session_state.auth_mode = "login"

    col_left, col_right = st.columns([1.1, 1], gap="large")

    with col_left:
        _render_form()

    with col_right:
        _render_image_panel()

    return "user" in st.session_state


def _render_image_panel():
    img_b64 = _robot_image_b64()
    if img_b64:
        bg = f"background-image: url('data:image/jpeg;base64,{img_b64}');"
    else:
        bg = "background: linear-gradient(160deg, #201a00, #0a0a0a);"

    st.markdown(
        f"""
        <div class="right-panel" style="{bg}">
            <div class="overlay">
                <h2>Welcome to Smart Access</h2>
                <p>Sign in to continue your personalized digital experience
                and unlock all exclusive features.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_form():
    st.markdown('<div class="auth-wrap">', unsafe_allow_html=True)
    st.markdown('<div class="auth-logo">R</div>', unsafe_allow_html=True)

    if st.session_state.auth_mode == "login":
        st.markdown('<div class="auth-title">Welcome back</div>', unsafe_allow_html=True)
        st.markdown('<div class="auth-sub">Sign in to ResearchPilot AI</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="auth-title">Create your account</div>', unsafe_allow_html=True)
        st.markdown('<div class="auth-sub">Start generating research reports</div>', unsafe_allow_html=True)

    tab_login, tab_signup = st.tabs(["Log In", "Sign Up"])

    with tab_login:
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="you@example.com", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)

        if st.button("Forgot password?", key="forgot_pw"):
            if not email:
                st.warning("Enter your email above first.")
            else:
                try:
                    send_password_reset(email)
                    st.success("Password reset email sent.")
                except AuthError as e:
                    st.error(str(e))

        if submitted:
            if not email or not password:
                st.warning("Enter both email and password.")
            else:
                try:
                    with st.spinner("Signing in..."):
                        user = sign_in(email, password)
                    st.session_state.user = user
                    st.rerun()
                except AuthError as e:
                    st.error(str(e))

    with tab_signup:
        with st.form("signup_form"):
            s_email = st.text_input("Email", placeholder="you@example.com", key="signup_email")
            s_password = st.text_input("Password", type="password", key="signup_password",
                                        help="At least 6 characters")
            s_confirm = st.text_input("Confirm password", type="password", key="signup_confirm")
            s_submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)

        if s_submitted:
            if not s_email or not s_password:
                st.warning("Fill in all fields.")
            elif s_password != s_confirm:
                st.warning("Passwords don't match.")
            else:
                try:
                    with st.spinner("Creating account..."):
                        user = sign_up(s_email, s_password)
                    st.session_state.user = user
                    st.rerun()
                except AuthError as e:
                    st.error(str(e))

    st.markdown('<div class="auth-divider">Or continue with</div>', unsafe_allow_html=True)
    _social_row()

    st.markdown('</div>', unsafe_allow_html=True)

    return "user" in st.session_state
