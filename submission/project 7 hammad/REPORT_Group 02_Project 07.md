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

- [ ] AWS Pricing Calculator estimates for three versions of one workload: all On-Demand, On-Demand with Reserved, and a mix using Spot
- [ ] A TCO comparison against running the same workload on-premises
- [ ] A review against all six Well-Architected pillars
- [ ] Ranked recommendations with estimated savings
- [ ] A before and after architecture diagram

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

## 6. Testing and results

_TBD._

## 7. Defend It

**Question:**

> Which recommendation would you implement first, and which would you refuse even though it saves money, and why?

**Our answer:**

_TBD._

## 8. What went wrong

_TBD — at least one real problem, how it was diagnosed, and how it was fixed._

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
