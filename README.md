# AI Lead Scoring & Auto-Routing Agent (Portfolio Demo)

Scores inbound sales leads using a hybrid of fast rule-based signals
(company size, source quality) and an LLM reading the lead's actual
message for real buying-intent signals — then auto-routes hot leads
to Slack (or console, if no webhook is set) and logs everything.

## Why this exists
Sales teams waste hours chasing bad leads while hot leads sit in an
inbox going cold. This demonstrates automating that triage.

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Get an OpenAI API key: https://platform.openai.com/api-keys
   Set it as an environment variable:
   ```
   export OPENAI_API_KEY="your-key-here"
   ```

3. (Optional) Get a Slack Incoming Webhook URL to see real notifications:
   https://api.slack.com/messaging/webhooks
   ```
   export SLACK_WEBHOOK_URL="your-webhook-url-here"
   ```
   If you skip this, hot leads just print to the console — the pipeline
   still runs end to end.

## Run it

```
python generate_leads.py   # creates leads.csv with 75 synthetic leads
python main.py              # scores every lead, routes HOT ones, saves scored_leads.csv
```

## What each file does

- `generate_leads.py` — synthetic lead data (swap for a real CSV/form export later)
- `scoring.py` — the actual scoring logic (rules + LLM)
- `main.py` — ties it together: load → score → route → save

## Live demo (Day 4)

Run the Streamlit app so a prospect can paste in a lead and watch it
get scored live, instead of reading code:

```
streamlit run app.py
```

This opens a local page where you fill in a lead's details, hit
"Score this lead," and see the tier, score breakdown, and the AI's
reasoning appear instantly.

### Deploying it so you have a shareable link (free)

1. Push this folder to a GitHub repo (public or private).
2. Go to https://share.streamlit.io , sign in with GitHub, and deploy
   the repo — point it at `app.py`.
3. In the app's settings, add `OPENAI_API_KEY` as a secret
   (Settings → Secrets), same as a `.env` file:
   ```
   OPENAI_API_KEY = "your-key-here"
   ```
4. You'll get a public URL like `yourapp.streamlit.app` — drop that
   straight into your Upwork profile and Loom video description.

Keep an eye on API usage if the link is public — anyone with the link
can trigger a scoring call. Fine for a demo running for a few days;
if you want it always-on later, add simple rate limiting or take it
down after your Loom is recorded.

## Portfolio pitch (use this framing in your Loom + Upwork description)

> "Built an AI agent that reads inbound sales leads, scores buying
> intent in real time, and automatically routes hot leads to the
> sales team's Slack — so reps spend time on the leads worth chasing
> instead of digging through every inquiry manually."
