import textwrap

import streamlit as st
from database import (
    get_all_leads,
    get_lead_by_id,
    get_lead_details,
    update_lead,
    update_lead_status,
    delete_lead,
    add_lead,
    find_duplicate_lead,
)

STATUS_OPTIONS = ["New", "Hot", "Warm", "Cold", "Contacted", "Qualified"]

BADGE_MAP = {
    "Hot": "badge-hot",
    "Warm": "badge-warm",
    "New": "badge-new",
    "Cold": "badge-cold",
}

# ============================================================
# Dropdown Options
# ============================================================

INDUSTRY_OPTIONS = [
    "Technology",
    "Software",
    "IT Services",
    "Finance",
    "Healthcare",
    "Manufacturing",
    "Retail",
    "Education",
    "Real Estate",
    "Automotive",
    "Other",
]

LOCATION_OPTIONS = [
    "India",
    "USA",
    "UK",
    "Germany",
    "Australia",
    "Other",
]

COMPANY_SIZE_OPTIONS = [
    "Startup",
    "Small",
    "Medium",
    "Enterprise",
    "Other",
]

JOB_TITLE_OPTIONS = [
    "CEO",
    "CTO",
    "Sales Manager",
    "Marketing Head",
    "Other",
]

LEAD_SOURCE_OPTIONS = [
    "LinkedIn",
    "Website",
    "Referral",
    "Cold Call",
    "Conference",
    "Other",
]

PURCHASE_TIMELINE_OPTIONS = [
    "Immediate",
    "1 Month",
    "3 Months",
    "6+ Months",
    "Other",
]

CRM_OPTIONS = [
    "Salesforce",
    "HubSpot",
    "Zoho CRM",
    "Excel",
    "No CRM",
    "Other",
]

PAIN_POINT_OPTIONS = [
    "Low Lead Conversion",
    "Poor Follow-up",
    "Manual Process",
    "No CRM",
    "Other",
]

BUSINESS_GOAL_OPTIONS = [
    "Increase Sales",
    "Improve Customer Retention",
    "Automate Sales",
    "Better Analytics",
    "Other",
]

BUDGET_CURRENCY_OPTIONS = [
    "Dollars ($)",
    "Rupees (₹)",
    "Other",
]


# ============================================================
# Sample Leads
# ============================================================

_SAMPLE_COMPANIES = [
    ("Nimbus Tech", "Technology", "Rahul Mehta", "rahul.mehta@nimbustech.io", "9810012345", "New"),
    ("Blue Harbor Inc", "Finance", "Sarah Collins", "sarah.collins@blueharbor.com", "9810023456", "Hot"),
    ("Fenwick Labs", "Healthcare", "Amit Sharma", "amit.sharma@fenwicklabs.com", "9810034567", "Warm"),
    ("Grantline Manufacturing", "Manufacturing", "Priya Nair", "priya.nair@grantline.com", "9810045678", "New"),
    ("Coral Retail Group", "Retail", "David Kim", "david.kim@coralretail.com", "9810056789", "Cold"),
    ("Vertex Financial", "Finance", "Meera Iyer", "meera.iyer@vertexfin.com", "9810067890", "Hot"),
    ("Solstice Health", "Healthcare", "John Abraham", "john.abraham@solsticehealth.com", "9810078901", "Qualified"),
    ("Ironclad Systems", "Technology", "Neha Verma", "neha.verma@ironcladsys.com", "9810089012", "Warm"),
    ("Harborline Retail", "Retail", "Kevin Rose", "kevin.rose@harborline.com", "9810090123", "New"),
    ("Prime Manufacturing Co", "Manufacturing", "Anjali Gupta", "anjali.gupta@primemfg.com", "9810001234", "Contacted"),
    ("Skyline Finance", "Finance", "Ravi Kumar", "ravi.kumar@skylinefin.com", "9810011235", "Hot"),
    ("Cedarwood Health", "Healthcare", "Sophia Turner", "sophia.turner@cedarwoodhealth.com", "9810022346", "New"),
    ("Quantum Retail", "Retail", "Arjun Reddy", "arjun.reddy@quantumretail.com", "9810033457", "Warm"),
    ("Northgate Tech", "Technology", "Emily Davis", "emily.davis@northgatetech.com", "9810044568", "Qualified"),
    ("Bridgeline Manufacturing", "Manufacturing", "Karan Malhotra", "karan.malhotra@bridgeline.com", "9810055679", "Cold"),
    ("Anchor Financial", "Finance", "Isha Kapoor", "isha.kapoor@anchorfin.com", "9810066780", "New"),
    ("Wellspring Health", "Healthcare", "Michael Chen", "michael.chen@wellspringhealth.com", "9810077891", "Hot"),
    ("Retail Nexus", "Retail", "Divya Menon", "divya.menon@retailnexus.com", "9810088902", "Contacted"),
    ("Coreline Technologies", "Technology", "Sam Wilson", "sam.wilson@corelinetech.com", "9810099013", "Warm"),
    ("Summit Manufacturing", "Manufacturing", "Pooja Rao", "pooja.rao@summitmfg.com", "9810000124", "New"),
]


def _build_sample_leads():
    leads = []

    for i, (
        company,
        industry,
        contact,
        email,
        phone,
        status,
    ) in enumerate(_SAMPLE_COMPANIES, start=1):

        lead_id = f"sample-{i}"

        leads.append(
            (
                lead_id,
                company,
                industry,
                contact,
                email,
                phone,
                status,
                "2026-07-01",
            )
        )

    return leads


def _is_sample(lead_id):
    return isinstance(lead_id, str) and lead_id.startswith("sample-")


def _get_sample_lead(lead_id):
    for lead in _build_sample_leads():
        if lead[0] == lead_id:
            return lead

    return None


def _badge_class(status):
    return BADGE_MAP.get(status, "badge-new")


def _html(raw):
    """
    Strip common leading whitespace from a multi-line HTML string.

    Without this, HTML built from an f-string inside deeply-nested
    `with` blocks keeps the Python source's indentation as part of
    the string. Markdown treats 4+ leading spaces as an "indented
    code block", so the tags get printed as literal text instead of
    being rendered as HTML. Dedent + strip fixes that.
    """
    return textwrap.dedent(raw).strip()


# ============================================================
# Dropdown Helper
# ============================================================

def _dropdown_with_other(
    label,
    options,
    default_value="",
    key=None,
):
    """
    Displays a dropdown, with its "Other" text input placed in a
    column right next to it (same row) rather than stacked below it.

    Stacking the "Enter X" box below the dropdown was what caused the
    misalignment: it silently added an extra row's worth of height to
    whichever macro-column happened to have "Other" selected, so that
    column's fields drifted out of sync with the neighboring column.
    Keeping the dropdown and its text box in the same row means every
    field takes up the same vertical space whether "Other" is picked
    or not, so both columns stay lined up.
    """

    current_value = default_value or ""

    if current_value in options and current_value != "Other":
        selected_index = options.index(current_value)
    else:
        selected_index = options.index("Other") if "Other" in options else 0

    dropdown_col, other_col = st.columns(2)

    with dropdown_col:
        selected = st.selectbox(
            label,
            options,
            index=selected_index,
            key=key,
        )

    with other_col:
        if selected == "Other":
            other_value = st.text_input(
                f"Enter {label.lower()}",
                value="" if current_value in options else current_value,
                key=f"{key}_other" if key else f"{label}_other",
            )

            return other_value.strip()

        # Keep an empty placeholder here (same label height as a real
        # widget) so the row height matches fields where "Other" IS
        # selected, keeping every row the same height either way.
        st.markdown(
            "<div style='height:2.6rem;'>&nbsp;</div>",
            unsafe_allow_html=True,
        )

    return selected


# ============================================================
# Add Lead Form
# ============================================================

def _render_add_lead_form():

    with st.form("add_lead_form", clear_on_submit=True):

        st.markdown("#### Basic lead information")

        col1, col2 = st.columns(2)

        with col1:
            company_name = st.text_input("Company name")
            contact_name = st.text_input("Contact name")
            email = st.text_input("Email")
            phone = st.text_input("Phone")

        with col2:
            location = st.text_input("Location")
            industry = st.text_input("Industry")
            company_size = st.text_input("Company size")
            job_title = st.text_input("Job title")

        st.markdown("#### Budget information")

        budget_col1, budget_col2 = st.columns(2)

        with budget_col1:
            budget_currency = st.text_input(
                "Budget currency",
                placeholder="Example: Dollars ($), Rupees (₹)"
            )

        with budget_col2:
            budget_amount = st.text_input(
                "Budget amount",
                placeholder="Example: 50000"
            )

        st.markdown("#### Sales information")

        sales_col1, sales_col2 = st.columns(2)

        with sales_col1:
            lead_source = st.text_input(
                "Lead source",
                placeholder="Example: LinkedIn, Website, Referral"
            )

            purchase_timeline = st.text_input(
                "Purchase timeline",
                placeholder="Example: Immediate, 3 Months, 6+ Months"
            )

            current_crm = st.text_input(
                "Current CRM",
                placeholder="Example: Salesforce, HubSpot, Zoho CRM"
            )

        with sales_col2:
            pain_points = st.text_input(
                "Pain points",
                placeholder="Example: Low lead conversion, Manual follow-up"
            )

            business_goals = st.text_input(
                "Business goals",
                placeholder="Example: Increase sales, Automate sales"
            )

            status = st.selectbox(
                "Status",
                STATUS_OPTIONS,
                key="add_status",
            )

        notes = st.text_area("Notes")

        submitted = st.form_submit_button(
            "Add lead",
            use_container_width=True,
        )

        if submitted:

            fields = {
                "Company name": company_name,
                "Industry": industry,
                "Contact name": contact_name,
                "Email": email,
                "Phone": phone,
            }

            missing = [
                name
                for name, val in fields.items()
                if not val or not val.strip()
            ]

            if missing:
                st.error(
                    f"All basic fields are required. "
                    f"Missing: {', '.join(missing)}"
                )

            else:

                duplicate = find_duplicate_lead(
                    email.strip(),
                    phone.strip(),
                )

                if duplicate:

                    st.warning(
                        "A lead with this email or phone already exists: "
                        f"{duplicate[1]}"
                    )

                else:

                    result = add_lead(
                        company_name=company_name.strip(),
                        industry=industry.strip(),
                        contact_name=contact_name.strip(),
                        email=email.strip(),
                        phone=phone.strip(),
                        location=location.strip(),
                        company_size=company_size.strip(),
                        job_title=job_title.strip(),
                        budget_currency=budget_currency.strip(),
                        budget_amount=budget_amount.strip(),
                        lead_source=lead_source.strip(),
                        purchase_timeline=purchase_timeline.strip(),
                        current_crm=current_crm.strip(),
                        pain_points=pain_points.strip(),
                        business_goals=business_goals.strip(),
                        status=status,
                        notes=notes.strip(),
                    )

                    st.session_state.selected_lead_id = result.get(
                        "id",
                        result.get("lead_id"),
                    )

                    st.session_state.show_add_form = False

                    st.success("Lead added successfully.")

                    st.rerun()
# ============================================================
# Search List
# ============================================================

def _render_search_list(leads):

    with st.container(height=520, border=True):

        search = st.text_input(
            "Search leads",
            placeholder="Search by company or contact name",
            label_visibility="collapsed",
        )

        filtered = leads

        if search:

            q = search.lower().strip()

            filtered = [
                l
                for l in leads
                if q in l[1].lower()
                or q in l[3].lower()
            ]

        total_matches = len(filtered)

        filtered = filtered[:20]

        count_label = (
            f"{total_matches} lead"
            f"{'s' if total_matches != 1 else ''}"
        )

        if total_matches > 20:

            count_label += (
                " (showing first 20 — refine your search)"
            )

        st.markdown(
            _html(
                f"""
                <p style='font-size:12.5px;
                color:var(--text-secondary, #8a7563);
                margin:6px 0 10px;'>
                {count_label}
                </p>
                """
            ),
            unsafe_allow_html=True,
        )

        if not filtered:

            st.info(
                "No leads match your search."
            )

            return

        for lead in filtered:

            (
                lead_id,
                company,
                industry,
                contact,
                email,
                phone,
                status,
                created_at,
            ) = lead

            is_selected = (
                st.session_state.get(
                    "selected_lead_id"
                ) == lead_id
            )

            badge_class = _badge_class(
                status or "New"
            )

            with st.container(border=True):

                info_col, btn_col = st.columns(
                    [3, 1],
                    vertical_alignment="center",
                )

                with info_col:

                    active_class = (
                        "lead-list-item-active"
                        if is_selected
                        else ""
                    )

                    st.markdown(
                        _html(
                            f"""
                            <div class="lead-list-item {active_class}">
                                <div class="lead-company">
                                    {company}
                                    <span class="badge {badge_class}">
                                        {status or 'New'}
                                    </span>
                                </div>
                                <div class="lead-meta">
                                    {contact}
                                    &nbsp;|&nbsp;
                                    {industry}
                                </div>
                            </div>
                            """
                        ),
                        unsafe_allow_html=True,
                    )

                with btn_col:

                    if st.button(
                        "Viewing"
                        if is_selected
                        else "View",
                        key=f"select_{lead_id}",
                        use_container_width=True,
                        disabled=is_selected,
                    ):

                        st.session_state.selected_lead_id = lead_id

                        st.rerun()


# ============================================================
# Detail Panel
# ============================================================

def _render_detail_panel():

    lead_id = st.session_state.get(
        "selected_lead_id"
    )

    if lead_id is None:

        st.markdown(
            _html(
                """
                <div class="lead-empty-state">
                    <p>
                        Select a lead from the list to view details
                    </p>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

        return

    # --------------------------------------------------------
    # Sample Lead
    # --------------------------------------------------------

    if _is_sample(lead_id):

        lead = _get_sample_lead(
            lead_id
        )

        if lead is None:

            st.session_state.selected_lead_id = None

            return

        (
            _,
            company,
            industry,
            contact,
            email,
            phone,
            status,
            created_at,
        ) = lead

        st.markdown(
            _html(
                f"""
                <div class="detail-header">
                    <h3>{company}</h3>
                    <span class="badge {_badge_class(status or 'New')}">
                        {status or 'New'}
                    </span>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

        st.caption(
            "Sample lead — for reference only, "
            "not stored in your database."
        )

        col1, col2 = st.columns(2)

        with col1:

            st.text_input(
                "Company name",
                value=company,
                disabled=True,
            )

            st.text_input(
                "Contact name",
                value=contact,
                disabled=True,
            )

            st.text_input(
                "Email",
                value=email,
                disabled=True,
            )

        with col2:

            st.text_input(
                "Industry",
                value=industry,
                disabled=True,
            )

            st.text_input(
                "Phone",
                value=phone,
                disabled=True,
            )

            st.text_input(
                "Status",
                value=status,
                disabled=True,
            )

        return

    # --------------------------------------------------------
    # Real Lead
    # --------------------------------------------------------

    lead = get_lead_by_id(
        lead_id
    )

    if lead is None:

        st.session_state.selected_lead_id = None

        st.info(
            "That lead no longer exists."
        )

        return

    # Get full lead details from backend
    full_lead = get_lead_details(
        lead_id
    )

    if full_lead is None:

        st.session_state.selected_lead_id = None

        st.info(
            "That lead no longer exists."
        )

        return

    # --------------------------------------------------------
    # Existing Lead Data
    # --------------------------------------------------------

    company = full_lead.get(
        "company",
        "",
    )

    contact = full_lead.get(
        "name",
        "",
    )

    email = full_lead.get(
        "email",
        "",
    )

    phone = full_lead.get(
        "phone",
        "",
    )

    industry = full_lead.get(
        "industry",
        "",
    )

    location = full_lead.get(
        "location",
        "",
    )

    company_size = full_lead.get(
        "company_size",
        "",
    )

    job_title = full_lead.get(
        "job_title",
        "",
    )

    budget_currency = full_lead.get(
        "budget_currency",
        "",
    )

    budget_amount = full_lead.get(
        "budget_amount",
        "",
    )

    lead_source = full_lead.get(
        "lead_source",
        "",
    )

    purchase_timeline = full_lead.get(
        "purchase_timeline",
        "",
    )

    current_crm = full_lead.get(
        "current_crm",
        "",
    )

    pain_points = full_lead.get(
        "pain_points",
        "",
    )

    business_goals = full_lead.get(
        "business_goals",
        "",
    )

    status = full_lead.get(
        "status",
        "New",
    )

    notes = full_lead.get(
        "notes",
        "",
    )

    # --------------------------------------------------------
    # Detail Header
    # --------------------------------------------------------

    st.markdown(
        _html(
            f"""
            <div class="detail-header">
                <h3>{company}</h3>
                <span class="badge {_badge_class(status or 'New')}">
                    {status or 'New'}
                </span>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    # --------------------------------------------------------
    # Edit Lead Form
    # --------------------------------------------------------

    with st.form(
        f"edit_lead_{lead_id}"
    ):

        # ====================================================
        # Basic Lead Information
        # ====================================================

        st.markdown(
            "#### Basic lead information"
        )

        col1, col2 = st.columns(2)

        with col1:

            new_company = st.text_input(
                "Company name",
                value=company or "",
            )

            new_contact = st.text_input(
                "Contact name",
                value=contact or "",
            )

            new_email = st.text_input(
                "Email",
                value=email or "",
            )

            new_phone = st.text_input(
                "Phone",
                value=phone or "",
            )

        with col2:

            # Manual text input instead of dropdown
            new_location = st.text_input(
                "Location",
                value=location or "",
                placeholder="Example: Hyderabad, India",
            )

            # Manual text input instead of dropdown
            new_industry = st.text_input(
                "Industry",
                value=industry or "",
                placeholder="Example: Technology",
            )

            # Manual text input instead of dropdown
            new_company_size = st.text_input(
                "Company size",
                value=company_size or "",
                placeholder="Example: Enterprise",
            )

            # Manual text input instead of dropdown
            new_job_title = st.text_input(
                "Job title",
                value=job_title or "",
                placeholder="Example: CEO",
            )

        # ====================================================
        # Budget Information
        # ====================================================

        st.markdown(
            "#### Budget information"
        )

        budget_col1, budget_col2 = st.columns(2)

        with budget_col1:

            # Manual text input instead of dropdown
            new_budget_currency = st.text_input(
                "Budget currency",
                value=budget_currency or "",
                placeholder="Example: Dollars ($) or Rupees (₹)",
            )

        with budget_col2:

            new_budget_amount = st.text_input(
                "Budget amount",
                value=budget_amount or "",
                placeholder="Example: 50000",
            )

        # ====================================================
        # Sales Information
        # ====================================================

        st.markdown(
            "#### Sales information"
        )

        sales_col1, sales_col2 = st.columns(2)

        with sales_col1:

            # Manual text input instead of dropdown
            new_lead_source = st.text_input(
                "Lead source",
                value=lead_source or "",
                placeholder="Example: LinkedIn",
            )

            # Manual text input instead of dropdown
            new_purchase_timeline = st.text_input(
                "Purchase timeline",
                value=purchase_timeline or "",
                placeholder="Example: 3 Months",
            )

            # Manual text input instead of dropdown
            new_current_crm = st.text_input(
                "Current CRM",
                value=current_crm or "",
                placeholder="Example: Salesforce",
            )

        with sales_col2:

            # Manual text input instead of dropdown
            new_pain_points = st.text_input(
                "Pain points",
                value=pain_points or "",
                placeholder="Example: Manual follow-up, Low conversion",
            )

            # Manual text input instead of dropdown
            new_business_goals = st.text_input(
                "Business goals",
                value=business_goals or "",
                placeholder="Example: Increase sales, Automate process",
            )

            # Status dropdown is kept unchanged
            new_status = st.selectbox(
                "Status",
                STATUS_OPTIONS,
                index=(
                    STATUS_OPTIONS.index(status)
                    if status in STATUS_OPTIONS
                    else 0
                ),
            )

        # ====================================================
        # Notes
        # ====================================================

        new_notes = st.text_area(
            "Notes",
            value=notes or "",
            placeholder="Add any additional information about this lead...",
        )

        # ====================================================
        # Save / Delete Buttons
        # ====================================================

        save_col, delete_col = st.columns(
            [3, 1]
        )

        with save_col:

            save_clicked = st.form_submit_button(
                "Save changes",
                use_container_width=True,
            )

        with delete_col:

            delete_clicked = st.form_submit_button(
                "Delete",
                use_container_width=True,
            )

        # ====================================================
        # Save Changes
        # ====================================================

        if save_clicked:

            update_lead(
                lead_id=lead_id,
                company_name=new_company.strip(),
                industry=new_industry.strip(),
                contact_name=new_contact.strip(),
                email=new_email.strip(),
                phone=new_phone.strip(),
                location=new_location.strip(),
                company_size=new_company_size.strip(),
                job_title=new_job_title.strip(),
                budget_currency=new_budget_currency.strip(),
                budget_amount=new_budget_amount.strip(),
                lead_source=new_lead_source.strip(),
                purchase_timeline=new_purchase_timeline.strip(),
                current_crm=new_current_crm.strip(),
                pain_points=new_pain_points.strip(),
                business_goals=new_business_goals.strip(),
                status=new_status,
                notes=new_notes.strip(),
            )

            st.success(
                "Lead updated."
            )

            st.rerun()

        # ====================================================
        # Delete Clicked
        # ====================================================

        if delete_clicked:

            st.session_state.confirm_delete_id = lead_id

            st.rerun()

    # --------------------------------------------------------
    # Delete Confirmation
    # --------------------------------------------------------

    if (
        st.session_state.get(
            "confirm_delete_id"
        )
        == lead_id
    ):

        st.markdown(
            _html(
                f"""
                <div class="duplicate-alert">
                    <h4>Confirm deletion</h4>
                    <p>
                        Delete <b>{company}</b> permanently?
                        This can't be undone.
                    </p>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

        yes_col, no_col = st.columns(2)

        with yes_col:

            if st.button(
                "Yes, delete",
                key=f"confirm_yes_{lead_id}",
                use_container_width=True,
            ):

                delete_lead(
                    lead_id
                )

                st.session_state.selected_lead_id = None

                st.session_state.confirm_delete_id = None

                st.success(
                    f"'{company}' deleted."
                )

                st.rerun()

        with no_col:

            if st.button(
                "Cancel",
                key=f"confirm_no_{lead_id}",
                use_container_width=True,
            ):

                st.session_state.confirm_delete_id = None

                st.rerun()

# ============================================================
# Main Leads Page
# ============================================================

# ============================================================
# CSV Import
# ============================================================

def _render_csv_upload():
    st.markdown("#### Import leads from CSV")

    st.caption(
        "Upload a CSV file containing your lead information. "
        "Duplicate leads based on email or phone will be skipped."
    )

    uploaded_file = st.file_uploader(
        "Choose CSV file",
        type=["csv"],
        key="lead_csv_uploader",
    )

    if uploaded_file is None:
        return

    try:
        df = pd.read_csv(uploaded_file)

        if df.empty:
            st.warning("The uploaded CSV file is empty.")
            return

        # Required fields
        required_columns = [
            "name",
            "company",
            "email",
            "phone",
            "industry",
        ]

        missing_columns = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing_columns:
            st.error(
                "Missing required CSV columns: "
                + ", ".join(missing_columns)
            )
            return

        st.write(
            f"Found **{len(df)} lead(s)** in the CSV file."
        )

        if st.button(
            "Import CSV Leads",
            use_container_width=True,
            key="import_csv_leads",
        ):

            added_count = 0
            skipped_count = 0
            failed_count = 0

            progress = st.progress(0)

            optional_columns = [
                "location",
                "company_size",
                "job_title",
                "budget_currency",
                "budget_amount",
                "lead_source",
                "purchase_timeline",
                "current_crm",
                "pain_points",
                "business_goals",
                "status",
                "notes",
            ]

            for index, row in df.iterrows():

                try:
                    # Convert NaN values to empty strings
                    def get_value(column):
                        value = row.get(column, "")
                        if pd.isna(value):
                            return ""
                        return str(value).strip()

                    name = get_value("name")
                    company = get_value("company")
                    email = get_value("email")
                    phone = get_value("phone")
                    industry = get_value("industry")

                    # Check required values
                    if not all([
                        name,
                        company,
                        email,
                        phone,
                        industry,
                    ]):
                        failed_count += 1
                        continue

                    # Duplicate check
                    duplicate = find_duplicate_lead(
                        email,
                        phone,
                    )

                    if duplicate:
                        skipped_count += 1
                        continue

                    # Add lead to backend
                    add_lead(
                        company_name=company,
                        industry=industry,
                        contact_name=name,
                        email=email,
                        phone=phone,
                        location=get_value("location"),
                        company_size=get_value("company_size"),
                        job_title=get_value("job_title"),
                        budget_currency=get_value("budget_currency"),
                        budget_amount=get_value("budget_amount"),
                        lead_source=get_value("lead_source"),
                        purchase_timeline=get_value(
                            "purchase_timeline"
                        ),
                        current_crm=get_value("current_crm"),
                        pain_points=get_value("pain_points"),
                        business_goals=get_value(
                            "business_goals"
                        ),
                        status=get_value("status") or "New",
                        notes=get_value("notes"),
                    )

                    added_count += 1

                except Exception as e:
                    failed_count += 1
                    st.warning(
                        f"Could not import row {index + 2}: {e}"
                    )

                progress.progress(
                    (index + 1) / len(df)
                )

            st.success(
                f"CSV import completed! "
                f"Added: {added_count} | "
                f"Skipped duplicates: {skipped_count} | "
                f"Failed: {failed_count}"
            )

            if added_count > 0:
                st.info(
                    "Refresh the Leads list to see the imported leads."
                )

    except Exception as e:
        st.error(
            f"Could not read the CSV file: {e}"
        )

def show():

    if "selected_lead_id" not in st.session_state:

        st.session_state.selected_lead_id = None

    if "show_add_form" not in st.session_state:

        st.session_state.show_add_form = False

    header_col, button_col = st.columns(
        [5, 1]
    )

    with header_col:

        st.subheader(
            "Leads"
        )

    with button_col:

        if st.button(
            "+ Add lead",
            use_container_width=True,
        ):

            st.session_state.show_add_form = (
                not st.session_state.show_add_form
            )

    if st.session_state.show_add_form:

        _render_add_lead_form()

        st.markdown(
            "<div style='margin-bottom:8px;'></div>",
            unsafe_allow_html=True,
        )

    leads = (
        get_all_leads()
        + _build_sample_leads()
    )

    list_col, detail_col = st.columns(
        [1.2, 1.3]
    )

    with list_col:

        _render_search_list(
            leads
        )

    with detail_col:

        with st.container(
            height=520,
            border=True,
        ):

            _render_detail_panel()