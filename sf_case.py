"""Connect to Salesforce with an External Client App (client credentials) and create a Case."""
import os

import requests
from simple_salesforce import Salesforce


def connect() -> Salesforce:
    missing = [n for n in ("SF_CLIENT_ID", "SF_CLIENT_SECRET", "SF_MY_DOMAIN") if not os.environ.get(n)]
    if missing:
        raise SystemExit(f"Not set in this terminal: {', '.join(missing)}")

    domain = os.environ["SF_MY_DOMAIN"].strip().removeprefix("https://").rstrip("/")
    response = requests.post(
        f"https://{domain}/services/oauth2/token",
        data={
            "grant_type": "client_credentials",
            "client_id": os.environ["SF_CLIENT_ID"],
            "client_secret": os.environ["SF_CLIENT_SECRET"],
        },
        timeout=30,
    )
    if not response.ok:
        # The error reply holds no secrets, so it is safe to show.
        raise SystemExit(f"Salesforce login failed ({response.status_code}): {response.text}")

    body = response.json()
    return Salesforce(instance_url=body["instance_url"], session_id=body["access_token"])


def create_case(sf: Salesforce, subject: str, description: str, priority: str) -> str:
    result = sf.Case.create(
        {
            "Subject": subject,
            "Description": description,
            "Priority": priority,
            "Origin": "Email",
        }
    )
    return result["id"]


if __name__ == "__main__":
    sf = connect()
    case_id = create_case(sf, "Test case from Python", "Test data only.", "Low")
    print("Created case:", case_id)