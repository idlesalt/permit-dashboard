"""
Salesforce Configuration & Connection Placeholder

This module will handle authentication and connection to Salesforce
once the integration is ready. For now it contains:
  - Credential placeholders
  - Field mapping between CSV columns and Salesforce API names
  - Commented-out example connection code
  - Instructions for switching from demo CSV to live Salesforce data

PREREQUISITES for Salesforce integration:
  1. Install the simple-salesforce package:  pip install simple-salesforce
  2. Create a Connected App in Salesforce Setup -> App Manager
  3. Obtain: username, password, security_token, consumer_key, consumer_secret
  4. Store credentials in environment variables or Streamlit secrets (never in code)
"""

import os

# ---------------------------------------------------------------------------
# 1. CREDENTIALS — populate via environment variables or Streamlit secrets
# ---------------------------------------------------------------------------

SALESFORCE_USERNAME = os.environ.get("SF_USERNAME", "")
SALESFORCE_PASSWORD = os.environ.get("SF_PASSWORD", "")
SALESFORCE_SECURITY_TOKEN = os.environ.get("SF_SECURITY_TOKEN", "")
SALESFORCE_CONSUMER_KEY = os.environ.get("SF_CONSUMER_KEY", "")
SALESFORCE_CONSUMER_SECRET = os.environ.get("SF_CONSUMER_SECRET", "")

# Set to True once credentials are configured and you want live data
USE_SALESFORCE = False

# Use sandbox for testing before pointing at production
SALESFORCE_DOMAIN = "login"  # "login" for production, "test" for sandbox

# ---------------------------------------------------------------------------
# 2. FIELD MAPPING — CSV column name -> Salesforce API field name
#    Adjust these to match your org's custom object / field API names.
# ---------------------------------------------------------------------------

FIELD_MAP = {
    # CSV Column              Salesforce Field
    "Record_Id":              "Id",
    "Created_Date":           "CreatedDate",
    "Last_Modified_Date":     "LastModifiedDate",
    "Client_Name":            "Account__r.Name",          # lookup to Account
    "Project_Name":           "Name",                     # record Name field
    "Project_Manager":        "Project_Manager__r.Name",  # lookup to User/Contact
    "Jurisdiction_City":      "Site_City__c",
    "Jurisdiction_State":     "Site_State__c",
    "Permit_Type":            "Permit_Type__c",
    "Total_Budget":           "Total_Budget__c",
    "Billing_Progress":       "Billing_Progress__c",
    "Amount_Billed":          "Amount_Billed__c",
    "Proposal_Signed_Date":   "Proposal_Signed_Date__c",
    "Expected_Permit_Date":   "Expected_Permit_Date__c",
    "Project_Completion":     "Project_Completion__c",
    "Risk_Status":            "Risk_Status__c",
    "Issues":                 "Issues__c",
}

# The Salesforce object API name for permit projects
SF_OBJECT_NAME = "Permit_Project__c"

# SOQL query template — selects all mapped fields
SOQL_QUERY = f"""
    SELECT {', '.join(FIELD_MAP.values())}
    FROM {SF_OBJECT_NAME}
    WHERE IsDeleted = false
    ORDER BY LastModifiedDate DESC
"""

# ---------------------------------------------------------------------------
# 3. EXAMPLE CONNECTION CODE (uncomment when ready)
# ---------------------------------------------------------------------------

# from simple_salesforce import Salesforce
#
# def get_salesforce_connection() -> Salesforce:
#     """Authenticate and return a Salesforce connection instance."""
#     sf = Salesforce(
#         username=SALESFORCE_USERNAME,
#         password=SALESFORCE_PASSWORD,
#         security_token=SALESFORCE_SECURITY_TOKEN,
#         consumer_key=SALESFORCE_CONSUMER_KEY,
#         consumer_secret=SALESFORCE_CONSUMER_SECRET,
#         domain=SALESFORCE_DOMAIN,
#     )
#     return sf
#
#
# def query_permits(sf: Salesforce) -> list[dict]:
#     """Run the SOQL query and return records as a list of dicts."""
#     result = sf.query_all(SOQL_QUERY)
#     records = result.get("records", [])
#     # Strip Salesforce metadata keys
#     for rec in records:
#         rec.pop("attributes", None)
#     return records
#
#
# def update_record(sf: Salesforce, record_id: str, fields: dict) -> None:
#     """Update a single Permit_Project__c record in Salesforce.
#
#     Example — saving Risk_Status and Issues edits from the dashboard:
#         update_record(sf, "a1B2c3D4e5F6g7H8i", {
#             "Risk_Status__c": "Yellow",
#             "Issues__c": "Waiting on revised plans",
#         })
#     """
#     sf_object = getattr(sf, SF_OBJECT_NAME)
#     sf_object.update(record_id, fields)

# ---------------------------------------------------------------------------
# 4. SWITCHING FROM CSV TO SALESFORCE
# ---------------------------------------------------------------------------
#
# Steps:
#   a. Set environment variables SF_USERNAME, SF_PASSWORD, SF_SECURITY_TOKEN,
#      SF_CONSUMER_KEY, SF_CONSUMER_SECRET.
#      — For Streamlit Cloud, add these in App Settings -> Secrets.
#   b. Set USE_SALESFORCE = True above.
#   c. In data_loader.py the load_data() function already checks this flag
#      and will call the Salesforce path automatically.
#   d. Verify the FIELD_MAP matches your org's API names.
#   e. Test with SALESFORCE_DOMAIN = "test" (sandbox) first.
