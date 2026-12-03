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
- [ ] A TCO comparison against running the same workload on-premises
- [ ] A review against all six Well-Architected pillars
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
