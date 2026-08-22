"""
main.py
Runs the full pipeline: load leads -> score -> route hot leads -> save results.

Usage:
    python generate_leads.py   # creates leads.csv (run once)
    python main.py             # scores leads.csv, produces scored_leads.csv
"""
import csv
import os
import requests

from scoring import score_lead

# Optional: set this to a Slack Incoming Webhook URL to get real notifications.
# https://api.slack.com/messaging/webhooks
# If not set, hot leads just print to the console instead.
SLACK_WEBHOOK_URL = os.environ.get("SLACK_WEBHOOK_URL")


def load_leads(filename: str = "leads.csv") -> list[dict]:
    with open(filename, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def route_hot_lead(lead: dict):
    """Send a notification for HOT leads. Falls back to console output if no webhook is set."""
    message = (
        f":rotating_light: *HOT LEAD*: {lead['name']} @ {lead['company']}\n"
        f"Score: {lead['total_score']} | Industry: {lead['industry']} | Source: {lead['source']}\n"
        f'Message: "{lead["message"]}"\n'
        f"Why: {lead['intent_reason']}"
    )
    if SLACK_WEBHOOK_URL:
        requests.post(SLACK_WEBHOOK_URL, json={"text": message})
    else:
        print("\n[Would notify Slack]\n" + message + "\n")


def save_scored_leads(scored_leads: list[dict], filename: str = "scored_leads.csv"):
    fieldnames = list(scored_leads[0].keys())
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(scored_leads)
    print(f"Saved {len(scored_leads)} scored leads to {filename}")


def run_pipeline():
    leads = load_leads()
    scored_leads = []

    for lead in leads:
        scored = score_lead(lead)
        scored_leads.append(scored)
        if scored["tier"] == "HOT":
            route_hot_lead(scored)

    save_scored_leads(scored_leads)

    tier_counts = {"HOT": 0, "WARM": 0, "COLD": 0}
    for lead in scored_leads:
        tier_counts[lead["tier"]] += 1
    print(f"\nSummary: {tier_counts}")


if __name__ == "__main__":
    run_pipeline()
