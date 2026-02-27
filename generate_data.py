"""
Generate realistic demo data for the Permit Tracking Dashboard.

This script creates a CSV file (permits_data.csv) with sample data that mirrors
the structure of Salesforce objects. When the Salesforce integration is ready,
this file will no longer be needed — data_loader.py will pull directly from
Salesforce instead of reading the CSV.

Salesforce field mapping reference:
    Record_Id        -> Opportunity.Id or Custom_Object__c.Id
    Created_Date     -> CreatedDate
    Last_Modified_Date -> LastModifiedDate
    Client_Name      -> Account.Name
    Project_Name     -> Opportunity.Name or Project__c.Name
    Project_Manager  -> Owner.Name or Project_Manager__r.Name
    Jurisdiction_City -> Site_City__c
    Jurisdiction_State -> Site_State__c
    Permit_Type      -> Permit_Type__c (picklist)
    Total_Budget     -> Amount or Total_Budget__c
    Billing_Progress -> Billing_Progress__c (percent)
    Amount_Billed    -> Amount_Billed__c (currency, formula field)
    Proposal_Signed_Date -> CloseDate or Proposal_Signed_Date__c
    Expected_Permit_Date -> Expected_Permit_Date__c
    Project_Completion -> Project_Completion__c (percent)
    Risk_Status      -> Risk_Status__c (picklist: Red, Yellow, Green)
    Issues           -> Issues__c (long text area)
"""

import csv
import random
import string
import os
from datetime import datetime, timedelta

# Seed for reproducibility
random.seed(42)

# --- Reference Data ---

FIRST_NAMES = [
    "James", "Maria", "Robert", "Sarah", "Michael", "Jennifer", "David",
    "Lisa", "Richard", "Patricia", "Thomas", "Linda", "Christopher", "Karen",
    "Daniel", "Susan", "Matthew", "Nancy", "Anthony", "Emily",
]

LAST_NAMES = [
    "Anderson", "Martinez", "Thompson", "Garcia", "Robinson", "Clark",
    "Rodriguez", "Lewis", "Lee", "Walker", "Hall", "Allen", "Young",
    "King", "Wright", "Lopez", "Hill", "Scott", "Green", "Adams",
]

CLIENT_BRANDS = [
    "Target", "CVS", "Starbucks", "Walmart", "Home Depot", "Walgreens",
    "7-Eleven", "McDonald's", "Dunkin'", "Chipotle", "Panera Bread",
    "Costco", "Trader Joe's", "Whole Foods", "Rite Aid", "Dollar General",
    "Wawa", "ShopRite", "Chick-fil-A", "Popeyes", "Taco Bell",
    "Burger King", "Wendy's", "Dollar Tree", "AutoZone",
]

CITIES_BY_STATE = {
    "NY": [
        "New York", "Brooklyn", "Queens", "Bronx", "Staten Island",
        "Yonkers", "Buffalo", "Rochester", "Syracuse", "Albany",
        "White Plains", "New Rochelle", "Mount Vernon", "Hempstead",
    ],
    "NJ": [
        "Newark", "Jersey City", "Hoboken", "Paterson", "Elizabeth",
        "Edison", "Woodbridge", "Trenton", "Camden", "Clifton",
        "Cherry Hill", "Princeton", "Morristown", "Parsippany",
    ],
    "CT": [
        "Hartford", "New Haven", "Stamford", "Bridgeport", "Waterbury",
        "Norwalk", "Danbury", "Greenwich", "Fairfield", "West Hartford",
        "Milford", "Shelton", "Meriden", "Bristol",
    ],
}

PERMIT_TYPES = [
    "Building Permit",
    "Health Permit",
    "Entitlement Approval",
    "Fire Safety",
    "Sign Permit",
    "Zoning Variance",
]

SAMPLE_ISSUES = [
    "Zoning variance required",
    "Missing documentation from client",
    "City review delayed",
    "Environmental assessment pending",
    "Awaiting ADA compliance review",
    "Fire marshal inspection rescheduled",
    "Historical preservation review needed",
    "Neighbor objection filed",
    "Structural engineering review pending",
    "Revised plans required by planning board",
    "Waiting on updated site survey",
    "Client requested design changes",
    "Utility easement conflict",
    "Parking variance application pending",
    "Stormwater management plan revision needed",
    "",  # Many projects have no issues
    "",
    "",
    "",
    "",
]


def generate_salesforce_id() -> str:
    """Generate a Salesforce-style 18-character alphanumeric record ID."""
    chars = string.ascii_lowercase + string.digits
    return "".join(random.choice(chars) for _ in range(18))


def generate_data() -> list[dict]:
    """Generate all permit project records.

    Returns a list of dicts, each representing one permit project row.
    """
    records = []
    now = datetime.now()

    # Create 20 project managers
    managers = [
        f"{FIRST_NAMES[i]} {LAST_NAMES[i]}" for i in range(20)
    ]

    for manager in managers:
        # Each manager has 5 clients
        manager_clients = random.sample(CLIENT_BRANDS, 5)

        for brand in manager_clients:
            store_number = random.randint(1000, 9999)
            client_name = f"{brand} #{store_number}"

            # Each client has 5-10 permit projects
            num_projects = random.randint(5, 10)

            for _ in range(num_projects):
                state = random.choice(list(CITIES_BY_STATE.keys()))
                city = random.choice(CITIES_BY_STATE[state])
                permit_type = random.choice(PERMIT_TYPES)

                # Budget: $15,000 - $250,000
                budget = round(random.uniform(15000, 250000), 2)

                # Proposal signed: within last 6 months
                days_ago = random.randint(0, 180)
                proposal_date = now - timedelta(days=days_ago)

                # Expected permit: within next 6 months from now
                days_ahead = random.randint(1, 180)
                expected_date = now + timedelta(days=days_ahead)

                # Completion: 0-100%, weighted toward middle values
                completion = min(100, max(0, round(random.gauss(50, 25))))

                # Billing progress: loosely tracks completion but can differ
                billing = min(100, max(0, round(
                    completion + random.gauss(0, 10)
                )))

                amount_billed = round(budget * billing / 100, 2)

                # Risk status with logic
                days_remaining = (expected_date - now).days
                if completion < 30 and days_remaining < 30:
                    risk = "Red"
                elif completion < 50 and days_remaining < 60:
                    risk = random.choice(["Red", "Yellow"])
                elif completion < 70 and days_remaining < 45:
                    risk = "Yellow"
                elif completion >= 80:
                    risk = "Green"
                else:
                    risk = random.choices(
                        ["Green", "Yellow", "Red"], weights=[60, 30, 10]
                    )[0]

                # Issues: more likely if risk is Red/Yellow
                if risk == "Red":
                    issue = random.choice([i for i in SAMPLE_ISSUES if i] + [""])
                elif risk == "Yellow":
                    issue = random.choice(SAMPLE_ISSUES)
                else:
                    issue = random.choice(["", "", "", ""] + SAMPLE_ISSUES[:5])

                # Salesforce-style dates
                created_date = proposal_date - timedelta(days=random.randint(1, 14))
                modified_date = now - timedelta(
                    days=random.randint(0, 7),
                    hours=random.randint(0, 23),
                )

                project_name = (
                    f"{brand} {city} - {permit_type}"
                )

                records.append({
                    "Record_Id": generate_salesforce_id(),
                    "Created_Date": created_date.strftime("%Y-%m-%dT%H:%M:%S.000+0000"),
                    "Last_Modified_Date": modified_date.strftime("%Y-%m-%dT%H:%M:%S.000+0000"),
                    "Client_Name": client_name,
                    "Project_Name": project_name,
                    "Project_Manager": manager,
                    "Jurisdiction_City": city,
                    "Jurisdiction_State": state,
                    "Permit_Type": permit_type,
                    "Total_Budget": budget,
                    "Billing_Progress": billing,
                    "Amount_Billed": amount_billed,
                    "Proposal_Signed_Date": proposal_date.strftime("%Y-%m-%d"),
                    "Expected_Permit_Date": expected_date.strftime("%Y-%m-%d"),
                    "Project_Completion": completion,
                    "Risk_Status": risk,
                    "Issues": issue,
                })

    return records


def write_csv(records: list[dict], filepath: str = "permits_data.csv") -> None:
    """Write records to CSV."""
    if not records:
        return
    fieldnames = list(records[0].keys())
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)
    print(f"Generated {len(records)} records -> {filepath}")


if __name__ == "__main__":
    data = generate_data()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, "permits_data.csv")
    write_csv(data, output_path)
