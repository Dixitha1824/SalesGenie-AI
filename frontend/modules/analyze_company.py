import streamlit as st
from database import get_all_leads
from company_analysis import analyze_company


def show():
    st.subheader("Analyze Company")

    leads = get_all_leads()

    if not leads:
        st.info("No leads available. Please add a lead first.")
        return

    lead_options = {
        f"{l[1]} ({l[3]})": l
        for l in leads
    }

    selected = st.selectbox(
        "Select a lead to analyze",
        list(lead_options.keys())
    )

    if st.button("Run Analysis"):

        lead = lead_options[selected]

        with st.spinner("AI is analyzing the company..."):

            try:
                result = analyze_company(
                    lead[1],  # company
                    lead[2]   # industry
                )

                # Handle AI/backend failure
                if not result or not isinstance(result, dict):
                    st.error(
                        "AI analysis failed. The analysis service returned no result."
                    )
                    return

                # Safely read values
                qualification_score = result.get(
                    "qualification_score",
                    0
                )

                industry = result.get(
                    "industry",
                    lead[2]
                )

                insight = result.get(
                    "insight",
                    "No insight available."
                )

                opportunity = result.get(
                    "opportunity",
                    "No opportunity identified."
                )

                st.markdown("### Lead Intelligence")

                st.metric(
                    "Qualification Score",
                    f"{qualification_score} / 100"
                )

                st.write(
                    f"**Industry:** {industry}"
                )

                st.write(
                    f"**Insight:** {insight}"
                )

                st.write(
                    f"**Opportunity:** {opportunity}"
                )

            except Exception as e:

                st.error(
                    f"AI company analysis failed: {str(e)}"
                )