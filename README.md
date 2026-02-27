# Permit Tracking Dashboard

Interactive Streamlit dashboard for tracking permit projects, budgets, billing, and risk status across a portfolio of clients and project managers.

Currently uses generated demo data (CSV). Designed for a straightforward migration to Salesforce API when ready.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Generate demo data (creates permits_data.csv)
python generate_data.py

# Launch the dashboard
streamlit run app.py
```

The app auto-generates the CSV on first run if it doesn't exist, so `python generate_data.py` is optional.

## Project Structure

| File | Purpose |
|---|---|
| `app.py` | Main Streamlit dashboard UI |
| `data_loader.py` | Abstraction layer — loads from CSV now, Salesforce later |
| `salesforce_config.py` | Credentials, field mapping, example API code |
| `generate_data.py` | Generates realistic demo data (20 PMs, 100 clients, ~750 projects) |
| `permits_data.csv` | Generated demo data (not committed if using .gitignore) |
| `requirements.txt` | Python dependencies |

## Dashboard Features

- **Filters**: Project Manager, Client, Permit Type (multi-select), Proposal Signed date range, free-text search
- **Summary metrics**: Active projects, total budget, amount billed, average completion, risk counts, at-risk projects
- **Data table**: Sortable, paginated, color-coded risk rows, progress bars for billing and completion
- **Editable fields**: Risk Status (Red/Yellow/Green) and Issues — saves back to CSV
- **Export**: Download filtered data as CSV

## Switching to Salesforce

1. **Install the Salesforce client**:
   ```bash
   pip install simple-salesforce
   ```

2. **Configure credentials** — set these environment variables (or add to Streamlit Cloud Secrets):
   ```
   SF_USERNAME=your_user@company.com
   SF_PASSWORD=your_password
   SF_SECURITY_TOKEN=your_token
   SF_CONSUMER_KEY=your_connected_app_key
   SF_CONSUMER_SECRET=your_connected_app_secret
   ```

3. **Update field mapping** in `salesforce_config.py` — the `FIELD_MAP` dict maps CSV columns to your org's Salesforce API field names. Adjust to match your custom object/fields.

4. **Enable Salesforce** — set `USE_SALESFORCE = True` in `salesforce_config.py`.

5. **Uncomment the Salesforce code** in `salesforce_config.py` (connection + query functions) and `data_loader.py` (load/save implementations).

6. **Test on sandbox first** — set `SALESFORCE_DOMAIN = "test"` before pointing at production.

No changes to `app.py` are needed. The `data_loader.py` module handles the source switch transparently.

## Deployment to Streamlit Cloud

1. Push the repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and connect your repo.
3. Set the main file to `app.py`.
4. Add Salesforce credentials in **App Settings > Secrets** (if using Salesforce).
5. Deploy.

## Data Structure

Each record has Salesforce-style fields:

- `Record_Id` — 18-char alphanumeric ID
- `Created_Date`, `Last_Modified_Date` — ISO 8601 timestamps
- `Client_Name` — Brand + store number (e.g., "Target #4521")
- `Project_Name` — Brand + city + permit type
- `Project_Manager` — Full name
- `Jurisdiction_City`, `Jurisdiction_State` — NY/NJ/CT locations
- `Permit_Type` — Building Permit, Health Permit, Entitlement Approval, Fire Safety, Sign Permit, Zoning Variance
- `Total_Budget` — $15,000–$250,000
- `Billing_Progress` — 0–100%
- `Amount_Billed` — Budget × Billing %
- `Proposal_Signed_Date`, `Expected_Permit_Date` — Date fields
- `Project_Completion` — 0–100%
- `Risk_Status` — Red / Yellow / Green
- `Issues` — Free text
