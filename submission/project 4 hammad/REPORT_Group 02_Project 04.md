# Group 02 Final Project Report — Project 04

**Project:** Serverless REST API, Zero Servers, Pay per Request  
**Region:** `ap-southeast-2`  
**Deployment stack:** `grp02-task04`  
**Evidence date:** 30 November 2026

## 1. Team

| Member | Roll No. | GitHub username | Section owned |
|---|---|---|---|
| Muhammad Hammad | To be filled by student | `muhamad-hammad` | Project 04 implementation, tests, and report |

This report covers Member 1's Project 04 contribution. Other group projects have separate submission folders.

## 2. Executive summary

I deployed a small notes API using API Gateway, four Python Lambda functions, and DynamoDB. The API created, read, updated, and deleted a record successfully. It also returned useful errors for malformed JSON and missing records, and the malformed request appeared in CloudWatch Logs.

## 3. Architecture

![Project 04 architecture](diagrams/architecture.png)

An HTTP API routes each operation to its own Python Lambda function. The four functions share one DynamoDB table but each has a separate IAM execution role limited to its own DynamoDB action and CloudWatch log group. The DynamoDB table uses on-demand capacity. The public demo API was throttled to five requests per second with a burst of ten and deleted after testing. Production use would need authentication and stronger abuse protection.

## 4. Requirements and evidence

- [x] **Python Lambda functions for create, read, update, and delete.** [Deployed functions](screenshots/req-01-functions.png), [CLI record](code/evidence/req-01-functions.txt), and [handler source](code/).
- [x] **DynamoDB table as the data store.** [Table evidence](screenshots/req-02-table.png) and [CLI record](code/evidence/req-02-table.txt).
- [x] **API Gateway routes tested with sample requests.** [Routes and test evidence](screenshots/req-03-routes-and-tests.png), [CLI record](code/evidence/req-03-routes-and-tests.txt), and [measurements](code/test-results.csv).
- [x] **A least-privilege IAM execution role for the functions.** [Four scoped roles](screenshots/req-04-iam-roles.png) and [redacted policy record](code/evidence/req-04-iam-roles.txt).
- [x] **CloudWatch Logs evidence, including a deliberately triggered error.** [Error log evidence](screenshots/req-05-error-log.png) and [CLI record](code/evidence/req-05-error-log.txt).

The requirement screenshots are captures of the archived AWS CLI output. The underlying command results are also saved as text, with the AWS account ID redacted.

## 5. Implementation steps

1. Confirmed an existing USD 1 monthly AWS budget alert before provisioning. The budget was named `T02-Muhammad-Hammad-1USD-Monthly` and included a forecasted threshold notification.
2. Wrote four small Python handlers, one for each CRUD operation, and generated a [CloudFormation template](code/template.json) using [build_template.py](code/build_template.py). Each function has a dedicated execution role.
3. Validated the template using `aws cloudformation validate-template`, then deployed it with `aws cloudformation deploy --stack-name grp02-task04 --capabilities CAPABILITY_NAMED_IAM --region ap-southeast-2`.
4. Sent sample HTTP requests with [test_api.py](code/test_api.py). The [route screenshot](screenshots/req-03-routes-and-tests.png) includes the deployed route keys and measured responses.
5. Sent malformed JSON to `POST /items`; it returned HTTP 400 and the [CloudWatch error log](screenshots/req-05-error-log.png) recorded the rejection.
6. Captured the evidence, then deleted the stack. [Cleanup evidence](screenshots/cleanup-stack-deleted.png) and [CLI record](code/evidence/cleanup-stack-deleted.txt).

## 6. Testing and results

| Test | Expected | Observed | Response time |
|---|---:|---:|---:|
| Create | 201 | 201 | 2012.5 ms |
| Read | 200 | 200 | 1775.2 ms |
| Update | 200 | 200 | 1715.2 ms |
| Invalid JSON | 400 | 400 | 957.7 ms |
| Missing item | 404 | 404 | 963.8 ms |
| Delete | 200 | 200 | 1800.3 ms |
| Read after delete | 404 | 404 | 1024.6 ms |

These are seven single requests from the test client to the deployed API. They demonstrate correct behavior, but are not a statistically meaningful latency benchmark. The create, read, update, and delete sequence used one generated record ID. [Raw measurements](code/test-results.csv).

## 7. Defend It

**Question:** Under what conditions would this serverless design become slower or more expensive than a fleet of EC2 instances?

**Answer:** A Lambda function may have a cold start after an idle period, adding latency to its first request. Each request also passes through API Gateway before Lambda and DynamoDB. For a steady, high-volume workload, per-request API Gateway, Lambda, and database charges could exceed the fixed cost of efficiently used EC2 instances. Long-running or memory-heavy functions increase Lambda compute charges. EC2 can be cheaper when instances stay busy, but the team would then manage capacity, security updates, scaling, and availability. We would compare measured traffic, latency, and total monthly costs before changing architecture.

## 8. What went wrong

The first AWS CLI login used the wrong Region (`ap-south-1`). AWS reported that the project was assigned to `ap-southeast-2`. A same-device login attempt also failed at the local browser callback. Repeating login with `aws login --remote --region ap-southeast-2` resolved access. During implementation, the `sam` command was unavailable, so the project used a plain CloudFormation template generated with Python's standard library. The local Python executable was accessed through `py -3.14`.

## 9. Cost

- **Estimated monthly cost for this tiny classroom workload:** approximately USD 0 out of pocket while the account remains on its active AWS Free plan and has credits. This is an account-specific estimate, not a general guarantee. A sustained production workload needs a fresh estimate using [AWS Pricing Calculator](https://calculator.aws/) for API Gateway, Lambda, DynamoDB, and CloudWatch Logs.
- **Actual project cost:** the billing system had not yet finalized charges for this short deployment when evidence was captured. The project budget limit was USD 1; the stack was deleted after testing. Check the account billing dashboard later for the final amount.
- **Cost reduction without hurting reliability:** keep DynamoDB on-demand for low and unpredictable classroom traffic and retain short-lived logs rather than paying for provisioned idle capacity or long retention.

## 10. Cleanup

The CloudFormation stack `grp02-task04` was deleted after evidence collection. The `stack-delete-complete` waiter exited successfully. This stack owned the HTTP API, four Lambda functions, four IAM roles, log groups, and DynamoDB table. [Cleanup screenshot](screenshots/cleanup-stack-deleted.png) · [CLI record](code/evidence/cleanup-stack-deleted.txt).

## 11. Lessons learned

For production, add authentication, request limits appropriate to known clients, structured monitoring, automated deployment checks, and a longer log retention policy. Keep the DynamoDB permissions scoped separately for each function. Test both ordinary CRUD behavior and error responses.

## 12. Individual contributions

| Member | What they built | Key commits or pull requests |
|---|---|---|
| Muhammad Hammad | Task 4 code, infrastructure, live API testing, evidence, and report | Task 4 branch commits and pull request |
