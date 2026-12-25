"""Connect to a Salesforce developer org through the CLI and create one test Case."""
import json
import subprocess

from simple_salesforce import Salesforce

ORG_ALIAS = "devorg"


def run_sf(*args: str) -> dict:
    done = subprocess.run(
        ["sf", *args, "--target-org", ORG_ALIAS, "--json"],
        capture_output=True,
        text=True,
    )
    if done.returncode != 0:
        # Do not print stdout here: it could contain a secret.
        raise SystemExit(f"'sf {' '.join(args)}' failed. Run 'sf org list' to check the '{ORG_ALIAS}' login.")
    return json.loads(done.stdout)["result"]


def connect() -> Salesforce:
    instance_url = run_sf("org", "display")["instanceUrl"]
    token = run_sf("org", "auth", "show-access-token")["accessToken"]
    return Salesforce(instance_url=instance_url, session_id=token)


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