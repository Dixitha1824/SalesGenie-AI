import streamlit as st
from auth import create_user, authenticate_user


def _google_configured():
    """
    True only if Google OAuth credentials have been added to
    .streamlit/secrets.toml under [auth.google]. Without this,
    Streamlit's native st.login("google") has nothing to connect to.
    """
    try:
        return bool(st.secrets.get("auth", {}).get("google", {}).get("client_id"))
    except Exception:
        return False


def _try_google_login():
    if not _google_configured():
        st.warning(
            "Google sign-in isn't configured yet. Add your Google OAuth client "
            "credentials to `.streamlit/secrets.toml` under `[auth.google]` "
            "(client_id, client_secret) and a top-level `[auth]` block "
            "(redirect_uri, cookie_secret) to enable this button. See "
            "docs.streamlit.io for `st.login`."
        )
        return

    try:
        st.login("google")
    except Exception as e:
        st.error(f"Google sign-in failed to start: {e}")


def _brand_panel():
    st.markdown(
        """
        <div class="login-brand-panel">
            <div class="login-brand-avatar">SG</div>
            <h1>SalesGenie AI</h1>
            <p class="login-brand-tag">
                Your AI-powered sales assistant &mdash; qualify leads, write
                outreach, and track your pipeline in one place.
            </p>
            <ul class="login-brand-features">
                <li><span class="dot"></span>Smart lead scoring &amp; qualification</li>
                <li><span class="dot"></span>AI-generated outreach in seconds</li>
                <li><span class="dot"></span>Real-time pipeline &amp; performance insights</li>
                <li><span class="dot"></span>One-click CRM sync</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _header(title, subtitle):
    st.markdown(
        f"""
        <div class="login-form-title">{title}</div>
        <div class="login-form-subtitle">{subtitle}</div>
        """,
        unsafe_allow_html=True,
    )


def _render_login_form():
    _header("Welcome back", "Sign in to access your leads")

    with st.form("login_form"):
        identifier = st.text_input(
            "Username or Email", placeholder="you@example.com"
        )
        password = st.text_input(
            "Password", type="password", placeholder="••••••••"
        )
        submitted = st.form_submit_button("Log In", use_container_width=True)

        if submitted:
            ok, user, error = authenticate_user(identifier, password)
            if ok:
                st.session_state.authenticated = True
                st.session_state.current_user = user
                st.rerun()
            else:
                st.error(error)

    st.markdown('<div class="login-divider"><span>or</span></div>', unsafe_allow_html=True)

    if st.button("Continue with Google", use_container_width=True, key="google_login_btn"):
        _try_google_login()

    st.markdown(
        '<p class="login-footer">New to SalesGenie AI?</p>',
        unsafe_allow_html=True,
    )

    if st.button("Create Account", use_container_width=True, key="go_signup_btn"):
        st.session_state.auth_mode = "signup"
        st.rerun()


def _render_signup_form():
    _header("Create your account", "Start managing leads with SalesGenie AI")

    with st.form("signup_form"):
        username = st.text_input("Username", placeholder="janedoe")
        email = st.text_input("Email", placeholder="you@example.com")
        password = st.text_input(
            "Password", type="password", placeholder="At least 6 characters"
        )
        confirm_password = st.text_input(
            "Confirm Password", type="password", placeholder="Re-enter password"
        )
        submitted = st.form_submit_button("Create Account", use_container_width=True)

        if submitted:
            ok, message = create_user(username, email, password, confirm_password)
            if ok:
                st.success(message)
                st.session_state.auth_mode = "login"
            else:
                st.error(message)

    st.markdown('<div class="login-divider"><span>or</span></div>', unsafe_allow_html=True)

    if st.button("Continue with Google", use_container_width=True, key="google_signup_btn"):
        _try_google_login()

    if st.button("Back to Log In", use_container_width=True, key="go_login_btn"):
        st.session_state.auth_mode = "login"
        st.rerun()


def show():
    if "auth_mode" not in st.session_state:
        st.session_state.auth_mode = "login"

    st.markdown('<div class="login-page">', unsafe_allow_html=True)

    with st.container(key="login_shell"):
        col_brand, col_form = st.columns([1, 1.1], vertical_alignment="center")

        with col_brand:
            _brand_panel()

        with col_form:
            with st.container(key="login_form_panel"):
                if st.session_state.auth_mode == "login":
                    _render_login_form()
                else:
                    _render_signup_form()

    st.markdown("</div>", unsafe_allow_html=True)