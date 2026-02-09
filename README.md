# Support Ticket Prioritization — AI Operations Business Case

> **Interview Project — AI Operations Intern**

This repository contains my solution to the **AI Operations Intern Business Case Challenge** focused on improving customer support ticket prioritization for a global payroll and HR platform.

The goal of this project is **not to build a sentiment classifier**, but to design an **operationally useful system** that helps Customer Success teams identify **real churn risk** and **urgent customer situations**.

---

## 1. Problem Context

The platform processes thousands of contractor payments across 150+ countries.  
Customer Success handles **5,000+ support tickets per month**, ranging from simple inquiries to payment-blocking incidents.

### Current issue

The existing prioritization strategy relies heavily on **sentiment analysis**, which produces an **~85% false positive rate**.

This happens because:

- Frustration does not always imply urgency (e.g. regulatory complaints)
- Polite messages can hide critical problems (e.g. delayed payouts)
- Sentiment captures *emotion*, not *operational risk*

**Core insight:**  
> **Sentiment ≠ Actionability**

---

## 2. Design Philosophy

This solution was designed with an **AI Operations mindset**, prioritizing:

- **Actionability over prediction**
- **Interpretability over complexity**
- **Operational realism over theoretical accuracy**

Rather than building a black-box ML model, I implemented a **rule-based risk scoring system** grounded in signals that Customer Success teams already understand and trust.

This makes the system:
- Easy to explain
- Easy to tune
- Immediately usable in real workflows

---

## 3. How the Problem Was Approached

Instead of asking *“Is this customer angry?”*, the system asks:

> **“Is this customer at risk, and should CS act now?”**

To answer that, I modeled **risk as a combination of urgency, impact, and persistence**.

### Key signals used

| Signal | Why it matters |
|------|---------------|
| **Issue type** | Payment & technical issues block core workflows |
| **Recurrence (30 days)** | Repeated issues indicate structural problems |
| **Time open (≥7 days)** | Prolonged unresolved issues increase churn risk |
| **CS silence (≥5 days)** | Lack of response signals abandonment |
| **Account value (MRR / tier)** | Higher cost of churn |
| **Unassigned tickets** | Operational backlog indicator |

Sentiment was intentionally excluded as a primary signal and can be added later as a **low-weight contextual feature**.

---

## 4. Risk Scoring Strategy

Each open ticket receives a **Risk Score** based on weighted operational signals.

The score is designed to be:
- **Interpretable** — each point has a clear meaning
- **Composable** — signals can be added or removed easily
- **Operational** — thresholds map to real CS actions

Example logic (simplified):
risk_score =
issue_impact
	•	recurrence_penalty
	•	long_open_penalty
	•	cs_silence_penalty
	•	account_value_weight
	•	unassigned_penalty
Tickets are then classified as:
- **Low risk**
- **Medium risk**
- **High risk (requires immediate attention)**

---

## 5. Data & Pipeline

### Input data
- `tickets.csv`
- `clients.csv`
- `conversations.csv`
- `ticket_history.csv`

### Pipeline steps
1. Load and validate data
2. Engineer operational features
3. Compute risk score per ticket
4. Rank unresolved tickets by priority
5. Export actionable CSVs for CS

The pipeline is resilient to:
- Missing columns in historical data
- Non-existent output directories
- Schema differences between datasets

This mirrors real production constraints.

---

## 6. Outputs

The system generates:

- **`cs_prioritized_tickets.csv`**  
  → Ranked list of unresolved tickets CS should work on first

- **`tickets_scored_all.csv`**  
  → Full dataset with features and risk scores for analysis

These outputs are designed to be:
- Immediately usable
- Shareable with non-technical stakeholders
- Easy to plug into dashboards or alerts

---

## 7. Why This Solution Works Better Than Sentiment

| Sentiment-based | Risk-based (this solution) |
|----------------|----------------------------|
| Emotion-driven | Signal-driven |
| High false positives | High operational precision |
| Hard to explain | Fully interpretable |
| Reactive | Proactive |
| Ignores account value | Churn-aware |

This system prioritizes **what actually causes churn**, not what sounds emotional.

---

## 8. How to Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/run.py