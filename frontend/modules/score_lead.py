import streamlit as st
import requests
from database import get_all_leads

API_BASE = "http://127.0.0.1:8000"


def generate_lead_score(lead_id):
    """
    Calls the backend AI scoring API.
    Backend endpoint:
    POST /scoring/generate/{lead_id}
    """
    response = requests.post(
        f"{API_BASE}/scoring/generate/{lead_id}"
    )

    if response.status_code != 200:
        try:
            error_detail = response.json()
        except Exception:
            error_detail = response.text

        raise Exception(
            f"Scoring API failed ({response.status_code}): "
            f"{error_detail}"
        )

    return response.json()


def show():
    st.subheader("Score Lead")

    # Get real leads from backend
    leads = get_all_leads()

    if not leads:
        st.info(
            "No leads available. Please add a lead first."
        )
        return

    # Create dropdown
    lead_options = {
        f"{lead[1]} ({lead[3]})": lead
        for lead in leads
    }

    selected = st.selectbox(
        "Select a lead to score",
        list(lead_options.keys()),
    )

    if st.button(
        "Calculate Score",
        use_container_width=True,
    ):
        lead = lead_options[selected]

        # Tuple format:
        # (id, company, industry, name, email, phone, status, created_at)
        lead_id = lead[0]

        try:
            with st.spinner(
                "AI is analyzing the lead..."
            ):
                result = generate_lead_score(
                    lead_id
                )

            # Get REAL values returned by backend AI
            score = int(
                result.get(
                    "qualification_score",
                    0,
                )
            )

            conversion_probability = float(
                result.get(
                    "conversion_probability",
                    0,
                )
            )

            engagement_level = result.get(
                "engagement_level",
                "Unknown",
            )

            recommendation = result.get(
                "recommendation",
                "No recommendation available.",
            )

            next_best_action = result.get(
                "next_best_action",
                "No next action available.",
            )

            scoring_model = result.get(
                "scoring_model",
                "AI Scoring Model",
            )

            # Save result in session state
            st.session_state[
                "latest_lead_score"
            ] = result

            st.success(
                "AI lead scoring completed successfully!"
            )

            # -----------------------------------------
            # Score Display
            # -----------------------------------------

            st.markdown(
                "### AI Lead Score"
            )

            st.metric(
                "Qualification Score",
                f"{score} / 100",
            )

            # Backend returns probability between 0 and 1
            # Convert it to percentage only for display.
            conversion_percentage = (
                conversion_probability * 100
            )

            st.progress(
                min(
                    max(
                        conversion_probability,
                        0.0,
                    ),
                    1.0,
                )
            )

            st.write(
                f"**Conversion Probability:** "
                f"{conversion_percentage:.1f}%"
            )

            st.write(
                f"**Engagement Level:** "
                f"{engagement_level}"
            )

            # -----------------------------------------
            # AI Recommendation
            # -----------------------------------------

            st.markdown(
                "### AI Recommendation"
            )

            st.info(
                recommendation
            )

            # -----------------------------------------
            # Next Best Action
            # -----------------------------------------

            st.markdown(
                "### Next Best Action"
            )

            st.success(
                next_best_action
            )

            # -----------------------------------------
            # Priority
            # -----------------------------------------

            if score >= 80:

                st.success(
                    "Priority: High — "
                    "Highly Qualified Lead"
                )

            elif score >= 60:

                st.warning(
                    "Priority: Medium — "
                    "Needs Nurturing"
                )

            else:

                st.error(
                    "Priority: Low — "
                    "Requires Further Qualification"
                )

            st.caption(
                f"Scoring Model: {scoring_model}"
            )

        except requests.exceptions.ConnectionError:

            st.error(
                "Could not connect to the backend. "
                "Please make sure your FastAPI backend "
                "is running on http://127.0.0.1:8000."
            )

        except Exception as e:

            st.error(
                f"Failed to generate AI lead score: {e}"
            )