# Group 02 Final Project Report

**Project number and title:** Project 7 — Cloud Cost and Well-Architected Review

**AWS region used:** `ap-southeast-2` (Sydney)
**AWS account:** 551362152723 (profile `aws-project`)
**Resource name prefix:** `grp02-`

## 1. Team

| Member | Roll No. | GitHub username | Section owned |
|---|---|---|---|
| Muhammad Hammad | | muhamad-hammad | Requirements 1–5, Well-Architected review, recommendations |
| | | | |
| | | | |
| | | | |
| | | | |

## 2. Executive summary

_TBD — written once the evidence is collected._

## 3. Architecture

_TBD — before and after diagrams in `diagrams/`._

## 4. Requirements and evidence

From `projects/07-cost-and-well-architected-review.md`:

- [x] AWS Pricing Calculator estimates for three versions of one workload: all On-Demand, On-Demand with Reserved, and a mix using Spot — [§4.1](#41-requirement-1--three-pricing-calculator-estimates)
- [x] A TCO comparison against running the same workload on-premises — [§4.2](#42-requirement-2--tco-against-on-premises)
- [x] A review against all six Well-Architected pillars — [§4.3](#43-requirement-3--six-pillar-well-architected-review)
- [ ] Ranked recommendations with estimated savings
- [ ] A before and after architecture diagram

### 4.1 Requirement 1 — three Pricing Calculator estimates

All three estimates were built live in the public AWS Pricing Calculator
(`https://calculator.aws/`) and are shareable. Full configuration detail is
recorded in `code/evidence/step-02-pricing-calculator-estimates.txt`.

**Common assumptions:** region `ap-southeast-2` (Sydney), Amazon EC2
`t3.medium` (2 vCPU / 4 GiB, Linux, shared tenancy) at the On-Demand list
price of **0.0528 USD/hour** (38.544 USD/month at 730 h), consistent
workload at 100 % utilisation, no data transfer, no EBS or monitoring
add-ons — so only compute is compared.

The workload modelled is the **Project 4 CRUD API reimplemented on two EC2
nodes**. Reserved Instances and Spot Instances only exist for EC2, so the
same application has to be expressed as EC2 capacity for all three
procurement options to be meaningful. The actual build is serverless; that
comparison is the subject of §4.2 (TCO).

| # | Version | Configuration | Upfront | Monthly | 12 months |
|---|---|---|---|---|---|
| V1 | **All On-Demand** | 2 × t3.medium On-Demand | 0.00 USD | **77.09 USD** | 925.08 USD |
| V2 | **On-Demand + Reserved** | 1 × On-Demand + 1 × Standard RI (3 yr, No Upfront) | 0.00 USD | **55.18 USD** | 662.16 USD |
| V3 | **Mix using Spot** | 1 × On-Demand + 1 × Spot (65 % discount) | 0.00 USD | **52.03 USD** | 624.36 USD |

| # | Shareable estimate link |
|---|---|
| V1 | https://calculator.aws/#/estimate?id=4a87c86cd266768cd6b1815e5602a24c4ff4edd3 |
| V2 | https://calculator.aws/#/estimate?id=ff9c79e3015352e3f8fdd67c5d71cb733fb4cab6 |
| V3 | https://calculator.aws/#/estimate?id=036b70c60cde374b7e8f5c6b9fd5769b1d39a059 |

**Savings against V1**

| Version | Monthly saving | 12-month saving | % |
|---|---|---|---|
| V2 On-Demand + Reserved | 21.91 USD | 262.92 USD | 28.4 % |
| V3 Mix using Spot | 25.06 USD | 300.72 USD | 32.5 % |

V3 is nominally the cheapest, but half its capacity can be interrupted with
two minutes' notice. V2 buys a 30 % discount without giving up any
availability — which is why it is the recommendation carried into §4.4.

**Evidence:** `screenshots/req-01-*` (V1), `req-02-*` (V2), `req-03-*` (V3)
— each version has a totals screenshot, a services-table screenshot showing
the `grp02-p7` description, and a screenshot of its share link.

### 4.2 Requirement 2 — TCO against on-premises

Full model with sources: `code/evidence/step-03-tco-vs-onprem.txt`.
Three-year window, to match the 3-year Reserved Instance term in V2. Two
nodes, so the on-prem side has the same redundancy as the AWS side.

**On-premises, 3 years (cash basis)**

| # | Line item | Basis | 3-year cost |
|---|---|---|---|
| 1 | Server hardware | 2 × Dell PowerEdge R360 1U @ $5,298.99 | $10,598 |
| 2 | Hardware support | 3-yr NBD = 30 % of hardware | $3,179 |
| 3 | Colocation | 2 × 1U @ $99/mo (1 A power + 1 Gb/s included) | $7,128 |
| 4 | Metered power allowance | $25/mo above the included 1 A | $900 |
| 5 | Network extras | $25/mo (secondary cross-connect, bursts) | $900 |
| 6 | Operations labour | 0.05 FTE (≈ 2 h/week) @ $40/h | $12,480 |
| | **Total** | | **$35,185** |
| | **Monthly equivalent** | ÷ 36 | **$977/mo** |

Excluding labour the figure is $22,705 ($631/mo) — the conclusion does not
depend on treating staff time as a cost.

**The structural problem for on-prem at this scale:** you cannot buy
2 vCPU / 4 GB. The cheapest 1U Dell lists at $5,298.99 with 6 cores and
32 GB — about 6× the CPU and 8× the RAM this workload needs, paid for
whether it is used or not. Cloud prices the slice; on-prem prices the box.
That granularity gap is the biggest single driver of the difference, and it
is worst exactly where the workload is smallest.

**Same 3 years on AWS**

| Option | Monthly | 3-year | 3-year + ops* |
|---|---|---|---|
| V1 all On-Demand | 77.09 | 2,775 | 7,767 |
| V2 On-Demand + Reserved | 55.18 | 1,986 | 6,978 |
| V3 On-Demand + Spot | 52.03 | 1,873 | 6,865 |
| **On-premises** | **977** | **35,185** | **35,185** |

\* AWS is not zero-effort either, so 0.02 FTE (≈ 1 h/week, $4,992 over three
years) is added to the AWS figures. This is included on purpose so the
comparison is not rigged in cloud's favour.

**Result: on-prem costs about 5× more than AWS even after crediting AWS
with a non-zero operations load — $28,207 saved over three years (80 %).**

**And the build we actually shipped is cheaper still.** Project 4's API is
serverless (Lambda + API Gateway + DynamoDB), not EC2. At 1 million
requests/month, using prices checked on 2026-12-03:

| Component | List price | Free tier | You pay |
|---|---|---|---|
| API Gateway REST | $3.50 / M calls | 1 M calls/mo | $0.00 |
| Lambda requests | $0.20 / M | 1 M requests/mo | $0.00 |
| Lambda duration | ~$0.43 for 25,600 GB-s | 400,000 GB-s/mo | $0.00 |
| DynamoDB | — | 25 GB, 25 WCU + 25 RCU | $0.00 |

The free tier covers this workload roughly 15× over. Beyond the free tier
the steady-state cost is about **$4/month**. Cost Explorer confirms
$0.00 actual spend for November 2026 across every service in the account.

**Sensitivity:** stretching the window to five years (the hardware's
useful life) gives on-prem $51,577 = $860/mo against AWS V2 with ops of
about $11,631 — still 4.4× cheaper. The conclusion does not depend on the
window.

**Sources:** dell.com 1U listing (R360 $5,298.99); pcserverandparts.com
server cost guide 2026-08-21; rentcolocation.com price index 2026-10-23
(1U $99/mo); colocationscout.com (single server $79–150/mo);
`aws.amazon.com/lambda/pricing` and `/api-gateway/pricing`.

### 4.3 Requirement 3 — six-pillar Well-Architected review

The workload was registered in the **AWS Well-Architected Tool** as
`grp02-p7-serverless-crud-api` (id `55a9683754999a19ab714eca5851d265`,
region `ap-southeast-2`) and reviewed against the **AWS Well-Architected
Framework lens v2025-02-25** — the current official lens, which contains
exactly the six workload pillars the brief asks for. **All 57 questions
across all six pillars were answered, none left unanswered**, and every
answer carries a note citing the evidence it was based on (the Project 4
CloudFormation template, its report sections, the test results, and the
budget/Cost Explorer records from §2). Milestone 1 snapshots the result.
Full record: `code/evidence/step-04-well-architected-review.txt`.

**Result — risk counts per pillar**

| Pillar | HIGH | MEDIUM | NONE | Unanswered |
|---|---:|---:|---:|---:|
| Operational Excellence | 8 | 3 | 0 | 0 |
| Security | 8 | 3 | 0 | 0 |
| Reliability | 10 | 3 | 0 | 0 |
| Performance Efficiency | 4 | 1 | 0 | 0 |
| Cost Optimization | 6 | 4 | **1** | 0 |
| Sustainability | 0 | 6 | 0 | 0 |
| **Total** | **36** | **20** | **1** | **0** |

**How to read these numbers honestly.** The tool computes risk from how
many of a question's best-practice choices were *not* selected — it is a
coverage measure, not a prediction of incidents. This workload is a
deliberately minimal classroom API (one table, four 128 MB functions, no
VPC, no CI/CD, no alarms, no DR plan), so organisational-level practices
(a FinOps team, a threat model, game days, a data classification scheme)
are genuinely absent and each reads back as HIGH. The correct reading is
"this practice is not established at the level the framework expects",
not "failure imminent". Selecting every available choice to make the
scorecard green would have been score-padding, not a review — so we did
not. The one NONE confirms the method is discriminating, not broken.

**Pillar-by-pillar summary**

- **Operational Excellence (8H/3M)** — Strong: version control, tests,
  CloudFormation deploys with validation, documented RCA-style "what
  went wrong" sections. Weak: no observability beyond logs (no KPIs,
  dashboards, alerts), no incident/event process, no operational
  readiness review.
- **Security (8H/3M)** — Strong: four least-privilege roles (one
  DynamoDB action each), no secrets in code, HTTPS-only, encryption at
  rest by default. Weak: routes are `AuthorizationType: NONE` (public
  demo), no data classification, no incident-response plan, no security
  testing in the lifecycle.
- **Reliability (10H/3M)** — Strong: multi-AZ managed services,
  throttling, fast-fail validation, stateless handlers. Weak: no
  backups/PITR (deliberate for disposable data, but undocumented as a
  decision), no alarms, no DR plan or RTO/RPO, no resiliency testing.
- **Performance Efficiency (4H/1M)** — Strong: right-sized to 128 MB,
  purpose-built DynamoDB store, measured latencies (0.9–2.0 s). Weak:
  no load testing, no performance KPIs or regular metric review.
- **Cost Optimization (6H/4M/1 NONE)** — Strong: budget alert, Cost
  Explorer, calculator-based cost modelling, automated decommissioning
  via CloudFormation, **"evaluate the cost of effort" is the single
  fully-satisfied question** (automation for operations). Weak: no cost
  allocation tags, no per-workload attribution, no pricing-model
  *implementation* (nothing to commit to at this scale).
- **Sustainability (0H/6M)** — No high-risk questions at all:
  pay-per-request scales with demand, 1-day log retention, full
  teardown after each project, single-region placement, managed
  services throughout. The MEDIUMs are the missing organisational
  layer (no stated sustainability goals, no region-sustainability
  criterion in selection).

**Evidence:** the live tool state above; screenshots of the workload
overview and pillar pages in `screenshots/req-03-wa-*` once the console
session is available.

## 5. Implementation steps

### Step 1: Branch and report scaffold

Created `muhamad-hammad/project-07` off `main` and the
`submission/project 7 hammad/` tree (`code/`, `diagrams/`, `screenshots/`),
mirroring how Projects 4 and 5 are laid out in this repository.

### Step 2: Budget alert verified before any build

`README.md` requires an AWS budget alert before any resource is created.
Verified with the AWS MCP `run_script` tool rather than the console:

- Budget `T02-Muhammad-Hammad-1USD-Monthly`, 1.00 USD/month, `HEALTHY`
- Actual spend 0.00 USD, forecast 0.059 USD
- Alert `FORECASTED > 100 %`, state `OK`, email subscriber confirmed
- Cost Explorer for November 2026 returns 0.00 USD for every service

Evidence: `code/evidence/step-01-budget-alert.txt`

No new budget was created — a healthy, subscribed alert already existed,
so the requirement was met without duplicating resources.

### Step 3: Built three Pricing Calculator estimates

Built all three procurement versions of the workload in the public AWS
Pricing Calculator with Playwright, saved each one, and captured its
public share link (see §4.1 for the figures and links).

- V1 all On-Demand — 77.09 USD/month
- V2 On-Demand + Reserved (3 yr, No Upfront) — 55.18 USD/month
- V3 On-Demand + Spot (65 % discount) — 52.03 USD/month

Two problems had to be solved on the way:

1. **The calculator has moved.** `calculator.aws.amazon.com` no longer
   resolves at all (DNS failure). The current host is `https://calculator.aws/`.
2. **The Spot discount field defaults to `-1`**, which the calculator applies
   literally as a *negative* 1 % discount, producing 38.93 USD/month — more
   than On-Demand. The panel itself states the historical average discount
   for t3.medium is 65 %, so that value was entered explicitly to get the
   correct 13.49 USD/month.

Evidence: `code/evidence/step-02-pricing-calculator-estimates.txt`

### Step 4: Modelled the on-premises TCO

Built a three-year on-premises cost model for the same two-node workload
from published prices (hardware, support, colocation, power, network,
operations labour) and compared it against all three AWS estimates plus the
serverless build we actually shipped. See §4.2.

Headline: on-prem $35,185 over three years ($977/mo) against AWS V2 with a
non-zero operations allowance of $6,978 — about **5× cheaper on AWS**, and
the serverless build comes in at $0 in free tier / roughly $4 per month
afterwards.

The structural cause is granularity: the cheapest 1U server costs
$5,298.99 with 6 cores and 32 GB, against a workload that needs 2 vCPU and
4 GB per node. You pay for the box, not the slice.

Evidence: `code/evidence/step-03-tco-vs-onprem.txt`

### Step 5: Ran the six-pillar Well-Architected review

Registered `grp02-p7-serverless-crud-api` in the Well-Architected Tool
and answered all 57 questions of the official AWS Well-Architected
Framework lens (v2025-02-25) — every one of the six pillars, zero
unanswered — through the AWS MCP `run_script` tool, each answer with a
note citing the evidence behind it. Snapshot taken as Milestone 1.

Result: **36 HIGH, 20 MEDIUM, 1 NONE, 0 unanswered.** The tool scores
risk from unselected best-practice choices, so a minimal classroom API
naturally reads high on organisational-level practices; the report says
so plainly rather than padding the scorecard. Sustainability had zero
high-risk questions; Cost Optimization holds the single fully-satisfied
question ("evaluate the cost of effort" — the stack is deployed and
torn down by CloudFormation, not by hand).

Two API details worth recording:

1. `GetLensReview`/`ListAnswers` reject `MilestoneNumber: 0` — the
   parameter's minimum is 1, and milestone 1 does not exist until
   `CreateMilestone` is called. The initial read therefore omits the
   parameter entirely.
2. `CreateMilestone` does not take a `MilestoneNumber` — it is assigned
   by the service and returned in the response.

Evidence: `code/evidence/step-04-well-architected-review.txt`

## 6. Testing and results

_TBD._

## 7. Defend It

**Question:**

> Which recommendation would you implement first, and which would you refuse even though it saves money, and why?

**Our answer:**

_TBD._

## 8. What went wrong

**1. The AWS Pricing Calculator hostname is dead.**
The brief and every older walkthrough point at
`calculator.aws.amazon.com`. Navigating there failed with
`net::ERR_NAME_NOT_RESOLVED`, and `Resolve-DnsName` confirmed the name does
not resolve at all (unlike `aws.amazon.com`, which does). A web search for
the current address turned up the successor, `https://calculator.aws/`,
which loads and works. Diagnosis: DNS lookup first to prove it was name
resolution rather than a proxy or TLS problem, then a search for the moved
service. Cost: a few minutes.

**2. Spot was priced higher than On-Demand.**
The Spot panel's "Assume percentage discount for my estimate" field ships
pre-filled with `-1`. The calculator's own calculation display made the
bug obvious:

```
Spot discount: -1/100 = -0.01
1 instances x 0.0528 x 730 hours = 38.544000 USD
38.544000 USD - (38.544000 USD x -0.01) = 38.929440 USD
```

A negative discount *increases* the price, so V3 came out at 38.93 USD
against On-Demand's 38.54 USD — nonsense for spare capacity. The same panel
states "The historical average discount for t3.medium is 65 %", so entering
65 explicitly gave the correct 33.5 % reduction (13.49 USD). Diagnosis:
opening the "Show calculations" disclosure instead of trusting the total.
Cost: no money, but it would have silently produced a wrong answer in the
report.

**3. Screenshots of the wrong page were saved three times.**
A "Save estimate" modal stayed open across three separate navigations
because the close action clicked the dialog *element* rather than its
**Close modal** button. Every `fullPage` screenshot therefore captured the
same modal instead of the page behind it — and because the modal was
identical each time, the three files came out byte-for-byte identical
(same SHA-256). Caught by hashing the outputs rather than assuming that
differing filenames meant differing content. Fix: close the modal via its
named button, confirm it is absent from the accessibility snapshot before
shooting, then re-take and re-hash. A related mistake was issuing two
browser navigations in parallel — they share one browser, so the second
navigation overwrote the first and both screenshots showed the same
estimate. Browser-driving calls must be serialised.

## 9. Cost

- Estimated cost of running this design for one month: _TBD_
- Actual cost incurred during the project: _TBD_
- One change that would reduce cost without hurting reliability: _TBD_

## 10. Cleanup

_TBD — screenshots showing all resources deleted._

## 11. Lessons learned

_TBD._

## 12. Individual contributions

| Member | What they built | Key commits or pull requests |
|---|---|---|
| Muhammad Hammad | Project 7 branch, cost review, Well-Architected review | `muhamad-hammad/project-07` |
