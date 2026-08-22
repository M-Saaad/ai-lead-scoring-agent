"""
generate_leads.py
Generates realistic synthetic lead data for the Lead Scoring & Auto-Routing demo.
No real client data needed — this is standard practice for portfolio pieces.
"""
from faker import Faker
import random
import csv

fake = Faker()

INDUSTRIES = ["SaaS", "E-commerce", "Real Estate", "Healthcare",
              "Manufacturing", "Marketing Agency", "Fintech", "Education"]
SOURCES = ["Website Form", "LinkedIn Ad", "Cold Email Reply",
           "Referral", "Webinar Signup", "Google Ads"]
COMPANY_SIZES = ["1-10", "11-50", "51-200", "201-1000", "1000+"]

# Messages written to imply different levels of buying intent —
# this gives the LLM scorer something real to reason about.
MESSAGE_TEMPLATES = {
    "high_intent": [
        "We need this implemented before end of quarter, budget is approved.",
        "Our team is actively evaluating vendors this week, please send pricing.",
        "We've tried two other tools and they didn't work, need something ASAP.",
        "Can we schedule a call today or tomorrow? Ready to move fast.",
        "Our current process is costing us too much, need a fix this month.",
    ],
    "medium_intent": [
        "Just researching options for now, curious what you offer.",
        "We might need this in the next quarter or two.",
        "Can you send more info? Not ready to commit yet.",
        "Comparing a few vendors, no rush but would like details.",
    ],
    "low_intent": [
        "Just browsing, not sure if we need this.",
        "A friend told me to check this out, no specific need right now.",
        "What does your company even do?",
        "Not looking to buy anything, just curious.",
    ],
}


def generate_lead(lead_id: int) -> dict:
    intent_level = random.choices(
        ["high_intent", "medium_intent", "low_intent"],
        weights=[0.25, 0.4, 0.35],
    )[0]

    return {
        "lead_id": lead_id,
        "name": fake.name(),
        "company": fake.company(),
        "email": fake.company_email(),
        "industry": random.choice(INDUSTRIES),
        "company_size": random.choice(COMPANY_SIZES),
        "source": random.choice(SOURCES),
        "message": random.choice(MESSAGE_TEMPLATES[intent_level]),
        "_true_intent": intent_level,  # hidden ground truth, useful only for YOUR validation
    }


def generate_leads(n: int = 75) -> list[dict]:
    return [generate_lead(i + 1) for i in range(n)]


def save_to_csv(leads: list[dict], filename: str = "leads.csv"):
    fieldnames = [k for k in leads[0].keys() if k != "_true_intent"]
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for lead in leads:
            writer.writerow({k: v for k, v in lead.items() if k != "_true_intent"})
    print(f"Saved {len(leads)} leads to {filename}")


if __name__ == "__main__":
    leads = generate_leads(75)
    save_to_csv(leads)
