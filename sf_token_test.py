"""Check that the External Client App login works. Never prints the token or the secret."""
import os

import requests

names = ["SF_CLIENT_ID", "SF_CLIENT_SECRET", "SF_MY_DOMAIN"]
missing = [name for name in names if not os.environ.get(name)]
if missing:
    raise SystemExit(f"Not set in this terminal: {', '.join(missing)}. Run the export lines again.")

# Accept the domain with or without https:// and a trailing slash.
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

try:
    body = response.json()
except ValueError:
    raise SystemExit(f"Status {response.status_code}: the reply was not JSON. Check SF_MY_DOMAIN.")

if response.ok and "access_token" in body:
    print("Success: Salesforce issued a token.")
    print("Instance:", body["instance_url"])
else:
    print("Failed with status", response.status_code)
    print("Error:", body.get("error"))
    print("Description:", body.get("error_description"))
