"""
Permit Tracking Dashboard — Streamlit Application

Run with:  streamlit run app.py
"""

import datetime
import streamlit as st
import pandas as pd

from data_loader import load_data, save_data

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Permit Tracking Dashboard",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    /* Tighten spacing */
    .block-container { padding-top: 1.5rem; padding-bottom: 1rem; }

    /* Metric cards */
    .metric-card {
        background: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    .metric-card .value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #1a1a2e;
        line-height: 1.2;
    }
    .metric-card .label {
        font-size: 0.82rem;
        color: #6c757d;
        margin-top: 0.25rem;
    }

    /* Risk badges */
    .risk-red    { background: #dc3545; color: #fff; padding: 2px 10px; border-radius: 12px; font-weight: 600; font-size: 0.82rem; }
    .risk-yellow { background: #ffc107; color: #333; padding: 2px 10px; border-radius: 12px; font-weight: 600; font-size: 0.82rem; }
    .risk-green  { background: #28a745; color: #fff; padding: 2px 10px; border-radius: 12px; font-weight: 600; font-size: 0.82rem; }

    /* Progress bar */
    .progress-outer {
        background: #e9ecef;
        border-radius: 6px;
        height: 18px;
        width: 100%;
        overflow: hidden;
    }
    .progress-inner {
        height: 100%;
        border-radius: 6px;
        text-align: center;
        font-size: 0.72rem;
        font-weight: 600;
        color: #fff;
        line-height: 18px;
        white-space: nowrap;
    }

    /* Table header */
    .table-header {
        background: #1a1a2e;
        color: #ffffff;
        padding: 0.5rem 0.75rem;
        font-weight: 600;
        font-size: 0.82rem;
        border-bottom: 2px solid #16213e;
    }

    /* Hide Streamlit default elements for cleaner look */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def fmt_currency(val: float) -> str:
    return f"${val:,.2f}"


def risk_badge(status: str) -> str:
    cls = {"Red": "risk-red", "Yellow": "risk-yellow", "Green": "risk-green"}.get(status, "risk-green")
    return f'<span class="{cls}">{status}</span>'


def progress_bar_html(pct: float, color: str = "#4361ee") -> str:
    pct = max(0, min(100, pct))
    return (
        f'<div class="progress-outer">'
        f'<div class="progress-inner" style="width:{pct}%;background:{color};">'
        f'{pct:.0f}%</div></div>'
    )


# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------

@st.cache_data(ttl=30)
def get_data() -> pd.DataFrame:
    return load_data()


def refresh_data():
    """Clear cache and reload."""
    get_data.clear()


# Initialise session state for edits
if "edits" not in st.session_state:
    st.session_state.edits = {}  # {Record_Id: {"Risk_Status": ..., "Issues": ...}}

df = get_data()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown("## Permit Tracking Dashboard")
st.markdown("*Track permit projects, budgets, billing progress, and risk status across your portfolio.*")

# ---------------------------------------------------------------------------
# Filters
# ---------------------------------------------------------------------------
st.markdown("---")

filter_cols = st.columns([2, 2, 3, 3])

with filter_cols[0]:
    managers = sorted(df["Project_Manager"].unique())
    selected_manager = st.selectbox(
        "Project Manager",
        options=["All"] + managers,
        index=0,
    )

with filter_cols[1]:
    if selected_manager != "All":
        client_pool = sorted(df.loc[df["Project_Manager"] == selected_manager, "Client_Name"].unique())
    else:
        client_pool = sorted(df["Client_Name"].unique())
    selected_client = st.selectbox(
        "Client",
        options=["All"] + client_pool,
        index=0,
    )

with filter_cols[2]:
    permit_types = sorted(df["Permit_Type"].unique())
    selected_permits = st.multiselect(
        "Permit Types",
        options=permit_types,
        default=permit_types,
    )

with filter_cols[3]:
    date_min = df["Proposal_Signed_Date"].min()
    date_max = df["Proposal_Signed_Date"].max()
    if pd.isna(date_min):
        date_min = datetime.date.today() - datetime.timedelta(days=180)
    if pd.isna(date_max):
        date_max = datetime.date.today()
    date_range = st.date_input(
        "Proposal Signed Date Range",
        value=(date_min, date_max),
        min_value=date_min,
        max_value=date_max,
    )

# Text search
search_query = st.text_input("Search projects (client, project name, city, issues)…", "")

# Apply filters
filtered = df.copy()

if selected_manager != "All":
    filtered = filtered[filtered["Project_Manager"] == selected_manager]

if selected_client != "All":
    filtered = filtered[filtered["Client_Name"] == selected_client]

if selected_permits:
    filtered = filtered[filtered["Permit_Type"].isin(selected_permits)]

if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    start_d, end_d = date_range
    filtered = filtered[
        (filtered["Proposal_Signed_Date"] >= start_d)
        & (filtered["Proposal_Signed_Date"] <= end_d)
    ]

if search_query:
    q = search_query.lower()
    mask = (
        filtered["Client_Name"].str.lower().str.contains(q, na=False)
        | filtered["Project_Name"].str.lower().str.contains(q, na=False)
        | filtered["Jurisdiction_City"].str.lower().str.contains(q, na=False)
        | filtered["Issues"].str.lower().str.contains(q, na=False)
    )
    filtered = filtered[mask]

# Apply any unsaved edits from session state onto the filtered view
for rec_id, edits in st.session_state.edits.items():
    mask = filtered["Record_Id"] == rec_id
    for field, value in edits.items():
        filtered.loc[mask, field] = value

# ---------------------------------------------------------------------------
# Summary Metrics
# ---------------------------------------------------------------------------
st.markdown("---")

today = datetime.date.today()
thirty_days = today + datetime.timedelta(days=30)

total_projects = len(filtered)
total_budget = filtered["Total_Budget"].sum()
total_billed = filtered["Amount_Billed"].sum()
avg_completion = filtered["Project_Completion"].mean() if total_projects else 0

red_count = (filtered["Risk_Status"] == "Red").sum()
yellow_count = (filtered["Risk_Status"] == "Yellow").sum()
green_count = (filtered["Risk_Status"] == "Green").sum()

at_risk = filtered[
    (filtered["Project_Completion"] < 50)
    & (filtered["Expected_Permit_Date"] <= thirty_days)
]
at_risk_count = len(at_risk)

metric_cols = st.columns(7)

metrics = [
    ("Active Projects", f"{total_projects}"),
    ("Total Budget", fmt_currency(total_budget)),
    ("Amount Billed", fmt_currency(total_billed)),
    ("Avg Completion", f"{avg_completion:.1f}%"),
    ("🔴 Red", f"{red_count}"),
    ("🟡 Yellow", f"{yellow_count}"),
    ("🟢 Green", f"{green_count}"),
]

for col, (label, value) in zip(metric_cols, metrics):
    with col:
        st.markdown(
            f'<div class="metric-card"><div class="value">{value}</div>'
            f'<div class="label">{label}</div></div>',
            unsafe_allow_html=True,
        )

if at_risk_count > 0:
    st.warning(f"⚠️  **{at_risk_count} project(s) at risk** — under 50% complete with permit expected within 30 days.")

# ---------------------------------------------------------------------------
# Toolbar: sort, pagination, export
# ---------------------------------------------------------------------------
st.markdown("---")

toolbar = st.columns([2, 2, 1, 1, 1])

SORTABLE_COLUMNS = [
    "Client_Name", "Project_Name", "Jurisdiction_City", "Permit_Type",
    "Project_Manager", "Total_Budget", "Billing_Progress", "Amount_Billed",
    "Proposal_Signed_Date", "Expected_Permit_Date", "Project_Completion",
    "Risk_Status",
]

with toolbar[0]:
    sort_col = st.selectbox("Sort by", SORTABLE_COLUMNS, index=0)

with toolbar[1]:
    sort_dir = st.radio("Order", ["Ascending", "Descending"], horizontal=True, index=0)

with toolbar[2]:
    page_size = st.selectbox("Rows/page", [10, 25, 50, 100], index=1)

filtered_sorted = filtered.sort_values(
    sort_col,
    ascending=(sort_dir == "Ascending"),
    na_position="last",
).reset_index(drop=True)

total_pages = max(1, -(-len(filtered_sorted) // page_size))  # ceil division

with toolbar[3]:
    page_num = st.number_input("Page", min_value=1, max_value=total_pages, value=1, step=1)

with toolbar[4]:
    st.markdown(f"**{len(filtered_sorted)}** rows &middot; page {page_num}/{total_pages}", unsafe_allow_html=True)

start_idx = (page_num - 1) * page_size
page_df = filtered_sorted.iloc[start_idx: start_idx + page_size]

# ---------------------------------------------------------------------------
# Export button
# ---------------------------------------------------------------------------
export_cols = st.columns([1, 5])
with export_cols[0]:
    csv_bytes = filtered_sorted.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇ Export Filtered CSV",
        data=csv_bytes,
        file_name="permits_export.csv",
        mime="text/csv",
    )

# ---------------------------------------------------------------------------
# Data Table
# ---------------------------------------------------------------------------

DISPLAY_COLS = [
    "Client_Name", "Project_Name", "Jurisdiction_City", "Jurisdiction_State",
    "Permit_Type", "Project_Manager", "Total_Budget", "Billing_Progress",
    "Amount_Billed", "Proposal_Signed_Date", "Expected_Permit_Date",
    "Project_Completion", "Risk_Status", "Issues",
]

HEADERS = {
    "Client_Name": "Client",
    "Project_Name": "Project",
    "Jurisdiction_City": "City",
    "Jurisdiction_State": "State",
    "Permit_Type": "Permit Type",
    "Project_Manager": "PM",
    "Total_Budget": "Budget",
    "Billing_Progress": "Billing %",
    "Amount_Billed": "Billed",
    "Proposal_Signed_Date": "Proposal Signed",
    "Expected_Permit_Date": "Expected Permit",
    "Project_Completion": "Completion",
    "Risk_Status": "Risk",
    "Issues": "Issues",
}

if page_df.empty:
    st.info("No projects match your filters.")
else:
    # Build HTML table
    header_html = "".join(
        f'<th class="table-header">{HEADERS.get(c, c)}</th>' for c in DISPLAY_COLS
    )

    rows_html = ""
    for _, row in page_df.iterrows():
        billing_color = "#4361ee" if row["Billing_Progress"] < 80 else "#28a745"
        completion_val = row["Project_Completion"]
        if completion_val >= 75:
            comp_color = "#28a745"
        elif completion_val >= 40:
            comp_color = "#ffc107"
        else:
            comp_color = "#dc3545"

        risk_bg = {
            "Red": "rgba(220,53,69,0.08)",
            "Yellow": "rgba(255,193,7,0.08)",
            "Green": "rgba(40,167,69,0.05)",
        }.get(row["Risk_Status"], "transparent")

        cells = []
        for c in DISPLAY_COLS:
            val = row[c]
            if c == "Total_Budget":
                cells.append(f"<td>{fmt_currency(val)}</td>")
            elif c == "Amount_Billed":
                cells.append(f"<td>{fmt_currency(val)}</td>")
            elif c == "Billing_Progress":
                cells.append(f"<td>{progress_bar_html(val, billing_color)}</td>")
            elif c == "Project_Completion":
                cells.append(f"<td>{progress_bar_html(val, comp_color)}</td>")
            elif c == "Risk_Status":
                cells.append(f"<td>{risk_badge(val)}</td>")
            else:
                cells.append(f"<td>{val}</td>")

        rows_html += f'<tr style="background:{risk_bg};">{"".join(cells)}</tr>\n'

    table_html = f"""
    <div style="overflow-x:auto;">
    <table style="width:100%; border-collapse:collapse; font-size:0.82rem;">
        <thead><tr>{header_html}</tr></thead>
        <tbody>{rows_html}</tbody>
    </table>
    </div>
    """
    st.markdown(table_html, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Editable Risk & Issues Section
# ---------------------------------------------------------------------------
st.markdown("---")
st.markdown("### Edit Risk Status & Issues")
st.markdown("Select a project below to update its risk status or issues. Changes save back to the CSV.")

if not page_df.empty:
    project_options = page_df.apply(
        lambda r: f"{r['Record_Id']} — {r['Client_Name']} / {r['Project_Name']}", axis=1
    ).tolist()

    selected_project = st.selectbox("Select project to edit", project_options, index=0)
    selected_id = selected_project.split(" — ")[0]

    current_row = page_df[page_df["Record_Id"] == selected_id].iloc[0]

    edit_cols = st.columns([1, 3])

    with edit_cols[0]:
        new_risk = st.selectbox(
            "Risk Status",
            ["Green", "Yellow", "Red"],
            index=["Green", "Yellow", "Red"].index(current_row["Risk_Status"]),
            key=f"risk_{selected_id}",
        )

    with edit_cols[1]:
        new_issues = st.text_area(
            "Issues",
            value=current_row["Issues"],
            height=80,
            key=f"issues_{selected_id}",
        )

    if st.button("Save Changes", type="primary"):
        # Track edits in session state
        st.session_state.edits[selected_id] = {
            "Risk_Status": new_risk,
            "Issues": new_issues,
        }

        # Persist to CSV
        full_df = get_data()
        mask = full_df["Record_Id"] == selected_id
        full_df.loc[mask, "Risk_Status"] = new_risk
        full_df.loc[mask, "Issues"] = new_issues
        save_data(full_df)
        refresh_data()

        st.success(f"Saved changes for {current_row['Client_Name']} / {current_row['Project_Name']}.")

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.caption(
    "Permit Tracking Dashboard · Data source: "
    + ("Salesforce" if __import__("salesforce_config").USE_SALESFORCE else "Demo CSV")
    + f" · {len(df)} total records"
)
