"""
Data Loading Module for Permit Tracking Dashboard

This module abstracts where data comes from. Currently it reads from a local
CSV file (permits_data.csv). When Salesforce integration is enabled, it will
query Salesforce instead — no changes needed in app.py.

To switch to Salesforce:
    1. Configure salesforce_config.py (credentials + field map)
    2. Set USE_SALESFORCE = True in salesforce_config.py
    3. This module handles the rest automatically
"""

import os
import pandas as pd

from salesforce_config import USE_SALESFORCE, FIELD_MAP

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(DATA_DIR, "permits_data.csv")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def load_data() -> pd.DataFrame:
    """Load permit project data from the configured source.

    Returns a DataFrame with consistent column names regardless of whether
    the data came from CSV or Salesforce.
    """
    if USE_SALESFORCE:
        return _load_from_salesforce()
    return _load_from_csv()


def save_data(df: pd.DataFrame) -> None:
    """Persist changes back to the data source.

    Currently writes to CSV. When Salesforce is enabled, this will push
    updates via the Salesforce API instead.
    """
    if USE_SALESFORCE:
        _save_to_salesforce(df)
    else:
        _save_to_csv(df)


# ---------------------------------------------------------------------------
# CSV Implementation (current)
# ---------------------------------------------------------------------------

def _load_from_csv() -> pd.DataFrame:
    """Read permits_data.csv and return a cleaned DataFrame."""
    if not os.path.exists(CSV_PATH):
        # Auto-generate data if the CSV doesn't exist yet
        from generate_data import generate_data, write_csv
        records = generate_data()
        write_csv(records, CSV_PATH)

    df = pd.read_csv(CSV_PATH)

    # Parse date columns
    for col in ("Proposal_Signed_Date", "Expected_Permit_Date"):
        df[col] = pd.to_datetime(df[col], errors="coerce").dt.date

    for col in ("Created_Date", "Last_Modified_Date"):
        df[col] = pd.to_datetime(df[col], errors="coerce")

    # Ensure numeric columns
    for col in ("Total_Budget", "Billing_Progress", "Amount_Billed", "Project_Completion"):
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    # Fill missing text fields
    df["Issues"] = df["Issues"].fillna("")
    df["Risk_Status"] = df["Risk_Status"].fillna("Green")

    return df


def _save_to_csv(df: pd.DataFrame) -> None:
    """Write the full DataFrame back to CSV."""
    df.to_csv(CSV_PATH, index=False)


# ---------------------------------------------------------------------------
# Salesforce Implementation (future)
# ---------------------------------------------------------------------------

def _load_from_salesforce() -> pd.DataFrame:
    """Query Salesforce and return data as a DataFrame.

    Placeholder — uncomment and adapt once salesforce_config.py is set up.
    """
    # TODO: Uncomment when Salesforce credentials are configured
    #
    # from salesforce_config import get_salesforce_connection, query_permits
    #
    # sf = get_salesforce_connection()
    # records = query_permits(sf)
    #
    # # Build DataFrame from Salesforce records
    # df = pd.DataFrame(records)
    #
    # # Rename Salesforce API field names -> CSV-style column names
    # reverse_map = {v: k for k, v in FIELD_MAP.items()}
    # df.rename(columns=reverse_map, inplace=True)
    #
    # # Parse dates
    # for col in ("Proposal_Signed_Date", "Expected_Permit_Date"):
    #     df[col] = pd.to_datetime(df[col], errors="coerce").dt.date
    #
    # for col in ("Created_Date", "Last_Modified_Date"):
    #     df[col] = pd.to_datetime(df[col], errors="coerce")
    #
    # return df

    raise NotImplementedError(
        "Salesforce integration is not yet configured. "
        "Set USE_SALESFORCE = False in salesforce_config.py to use CSV data, "
        "or configure your Salesforce credentials."
    )


def _save_to_salesforce(df: pd.DataFrame) -> None:
    """Push updated records to Salesforce.

    Only sends rows that have been modified (Risk_Status or Issues changes
    from the dashboard UI).
    """
    # TODO: Uncomment when Salesforce credentials are configured
    #
    # from salesforce_config import get_salesforce_connection, update_record
    #
    # sf = get_salesforce_connection()
    #
    # # In practice you'd track which rows changed and only update those.
    # # For now, this shows the pattern:
    # for _, row in df.iterrows():
    #     update_record(sf, row["Record_Id"], {
    #         "Risk_Status__c": row["Risk_Status"],
    #         "Issues__c": row["Issues"],
    #     })

    raise NotImplementedError(
        "Salesforce save is not yet configured. "
        "Set USE_SALESFORCE = False in salesforce_config.py to save to CSV."
    )
