# Group 02 Final Project Report

**Project number and title:** Project 6: Elasticity Under Fire, Load Testing and Auto Scaling

## 1. Team
| Member | Roll No. | GitHub username | Section owned |
|---|---|---|---|
| Muhammad Ahmed Mirza | 23K-0010 | ahmedmirza1234 | All sections (build, load test, analysis, cleanup, report) |

## 2. Executive summary
We built an auto scaling web tier on AWS for a ticketing platform expecting a flash-sale spike: an Application Load Balancer in front of an Auto Scaling group (1 to 4 t3.micro instances) with a target tracking policy on average CPU (50%). Under a 12 minute Apache Bench load test (40 concurrent users, 44,826 requests, 0 failed) the group grew from 1 to 4 instances about 9 minutes after load first hit the site (5 minutes after the high-CPU alarm fired), and returned to 1 instance 24.6 minutes after the load stopped.

## 3. Architecture
![Architecture](diagrams/architecture.png)

The ALB (internet-facing, two Availability Zones) is the only public entry point and spreads requests across healthy instances. Instances only accept HTTP from the ALB security group, so they cannot be reached directly. A launch template (Amazon Linux 2023, t3.micro, user data in `code/user-data.sh`) makes every instance identical, so the Auto Scaling group can add and remove them safely. The target group health check (`/health`, every 10 s) decides when a new instance receives traffic. CloudWatch collects average CPU every minute (detailed monitoring) and group metrics, and a target tracking policy keeps CPU near 50%. Maximum size is 4 to limit cost.

## 4. Requirements and evidence
- [x] ALB and Auto Scaling group built from a launch template. Evidence: [req-01a-launch-template.png](screenshots/req-01a-launch-template.png), [req-01b-alb.png](screenshots/req-01b-alb.png), [req-01c-asg.png](screenshots/req-01c-asg.png)
- [x] Target-tracking scaling policy. Evidence: [req-02-target-tracking-policy.png](screenshots/req-02-target-tracking-policy.png), `code/scaling-policy.json`
- [x] Load test using Apache Bench. Evidence: [req-03a-load-test-start.png](screenshots/req-03a-load-test-start.png), [req-03b-load-test-result.png](screenshots/req-03b-load-test-result.png), [req-03b-load-test-result-2.png](screenshots/req-03b-load-test-result-2.png), `code/load-test-result.txt`
- [x] CloudWatch graphs showing scale out then scale in. Evidence: [req-04a-scale-out.png](screenshots/req-04a-scale-out.png), [req-04b-scale-in.png](screenshots/req-04b-scale-in.png), [req-04c-activity-history.png](screenshots/req-04c-activity-history.png), `code/scaling-activities.txt`
- [x] Written analysis of scaling time. Evidence: section 6

## 5. Implementation steps
### Step 1: Security groups
`ticket-alb-sg` accepts HTTP 80 from the internet; `ticket-ec2-sg` accepts HTTP 80 only from `ticket-alb-sg`.
![Security groups](screenshots/step-01-security-groups.png)
*ticket-ec2-sg inbound rule: HTTP 80 with the ALB security group as source.*

### Step 2: Launch template
`ticket-lt`: Amazon Linux 2023, t3.micro, no key pair, `ticket-ec2-sg`, detailed CloudWatch monitoring, user data from `code/user-data.sh` (a small Python web app that burns ~0.1 s of CPU per request and answers `/health`).
![Launch template](screenshots/req-01a-launch-template.png)
*Launch template ticket-lt with the AMI, instance type and security group.*

### Step 3: Target group and load balancer
`ticket-tg` (HTTP 80, health check `/health`, healthy 2, unhealthy 5, interval 10 s) behind `ticket-alb` (internet-facing, 2 AZs, listener HTTP 80).
![Load balancer](screenshots/req-01b-alb.png)
*ticket-alb in Active state across 2 Availability Zones.*

### Step 4: Auto Scaling group
`ticket-asg`: min 1, desired 1, max 4, attached to `ticket-tg`, ELB health checks, grace period 120 s, default instance warmup 120 s, group metrics collection enabled.
![Auto Scaling group](screenshots/req-01c-asg.png)
*ticket-asg details: capacity 1, limits 1 to 4, launch template ticket-lt.*

### Step 5: Scaling policy
Target tracking policy `ticket-cpu-50` on average CPU utilization, target 50%, scale-in enabled.
![Policy](screenshots/req-02-target-tracking-policy.png)
*Target tracking policy that keeps average CPU at 50%.*

### Step 6: Health check
After about 4 minutes the first instance was healthy and the ALB returned `Ticket sale OK from ip-172-31-97-75.ec2.internal`.
![Healthy target](screenshots/step-05-healthy-target.png)
![Browser](screenshots/step-05-browser.png)
*One healthy target, and the app answering through the ALB DNS name.*

### Step 7: Load test
Apache Bench from CloudShell: 40 concurrent users for 720 s (`code/load-test-ab.sh`).
![Load test](screenshots/req-03b-load-test-result.png)
*Apache Bench summary: 44,826 requests, 0 failed, 62.26 requests/sec.*

## 6. Testing and results
We sent 40 concurrent users to the ALB from AWS CloudShell. Our first two Apache Bench runs (started 22:29:23 and 22:31:19 PKT) were stopped with Ctrl+C after a minute or two and restarted, see [problem-02-aborted-ab-runs.png](screenshots/extra/problem-02-aborted-ab-runs.png). The load on the site therefore started at **22:29:23**, and the complete 12 minute run that produced the results below ran from 22:32:52 to 22:44:52. Times come from the ASG activity history, the AlarmHigh history and the Apache Bench output, converted to Pakistan time (UTC+5).

| Event | Time (PKT) | Minutes from load start/end |
|---|---|---|
| Load started (first ab run) | 22:29:23 | 0 |
| Final 12 minute ab run started | 22:32:52 | +3.5 |
| AlarmHigh went to ALARM | 22:33:11 | +3.8 |
| First scale-out launch began (1 to 2) | 22:33:20 | +4.0 |
| First new instance in service | 22:35:25 | +6.0 |
| Second scale-out launch began (2 to 4) | 22:36:21 | +7.0 |
| Group reached maximum size (4 in service) | 22:38:28 | +9.1 |
| Load stopped | 22:44:52 | 0 |
| AlarmHigh back to OK | 22:46:11 | +1.3 |
| AlarmLow went to ALARM / first scale-in began | 23:00:55 | +16.1 |
| Group back to 1 instance | 23:09:28 | +24.6 |

Requests/sec: **62.26** ; average latency: **0.642 s** ; median: **0.317 s** ; p99: **2.104 s** ; errors: **0 failed out of 44,826**

![Scale out](screenshots/req-04a-scale-out.png)
*Scale out: at 22:38 CPU is 99.8% and desired and in-service capacity are both 4.*

![Scale in](screenshots/req-04b-scale-in.png)
*Scale in: by 23:13 CPU is 0.2% and capacity is back to 1.*

![Activity history](screenshots/req-04c-activity-history.png)
*All launch and terminate activities with start and end times (UTC).*

**Analysis (why it took this long):**

- **Detection took about 4 minutes.** CPU is reported once a minute, and the target tracking high alarm needs 3 breaching one-minute datapoints before it fires. CPU went above 50% at about 22:30, and AlarmHigh fired at 22:33:11.
- **Scale out happened in two steps (1 to 2, then 2 to 4).** Target tracking sizes the group in proportion to how far CPU is above target. At 1 instance and ~100% CPU it doubled to 2. Two instances were still at ~100%, so at 22:36:11 it doubled again to 4, the maximum. Our load (40 users, ~0.1 s CPU per request) needed about 80 requests/sec of capacity. A t3.micro with 2 vCPUs serves about 20 requests/sec, so even 4 instances stayed near 100% CPU.
- **Each new instance took about 2 minutes to be ready.** Boot, user data, two passing health checks (2 × 10 s) and the 120 s warmup all happen between launch and the instance counting in the group metrics.
- **Users felt the delay.** The latency results fall into two groups: half the requests finished within 0.32 s (once 4 instances were serving), but about 25% took 1.4 to 2.1 s, which matches the minutes when only 1 instance was serving 40 users.
- **Scale in was deliberately slow.** The low alarm needs 15 minutes of low CPU, so the first instance was removed 16 minutes after the load stopped. Each termination then took about 6 minutes, because the target group's deregistration delay (300 s by default) lets in-flight requests finish before the instance is removed. The group was back to 1 instance 24.6 minutes after the load stopped.

## 7. Defend It
**Question:** What delayed scaling in your test, and how would you tune the policy for a real flash sale?

**Our answer:**

What delayed it, using our numbers:
1. **Detection: about 4 minutes.** CPU metrics arrive every minute and the high alarm needed 3 breaching datapoints, so it fired at 22:33:11, about 3.8 minutes after load started.
2. **Stepwise scaling: 3 more minutes.** Target tracking went 1 to 2 and only then 2 to 4, because 2 instances were still saturated. That second decision came 3 minutes after the first.
3. **Instance start-up: about 2 minutes per launch.** Boot, user data, health checks (2 × 10 s) and the 120 s warmup. In total it was 9.1 minutes from load start to 4 instances in service, and during that time p99 latency reached 2.1 s.
4. **Scale in: 24.6 minutes.** This is intentional: a 15 minute low alarm plus a 300 s deregistration delay per instance protect against flapping.

How we would tune it for a real flash sale:
1. **Scale before the sale.** The sale time is known, so a scheduled action should raise min and desired capacity (for example to 4) 15 minutes before it starts. This removes the 9 minute gap completely and is the biggest fix.
2. **Lower the CPU target to 35 to 40%.** This leaves headroom, so a spike does not saturate instances while new ones start.
3. **Add an `ALBRequestCountPerTarget` target tracking policy.** It reacts to the number of requests directly instead of waiting for CPU to rise.
4. **Start instances faster.** A pre-baked AMI with the app installed, or a warm pool of stopped instances, cuts the ~2 minute start-up.
5. **Detect faster.** High-resolution (10 s) custom metrics or step scaling with a large first step would avoid the 1 to 2 to 4 staircase.
6. **Size max capacity from the load test.** Our 40 users needed more than 4 t3.micro instances (CPU stayed at ~100%), so max size should be set from measured requests per second per instance, and the account's EC2 quota checked.
7. **Shorten the deregistration delay** (for example to 30 s) for this short-request app, so scale in finishes sooner after the sale.

## 8. What went wrong
**Problem 1: no scaling policy after creating the Auto Scaling group.**
Diagnosis: the Automatic scaling tab showed "Dynamic scaling policies (0)" and the status was "Updating capacity" ([problem-01-no-scaling-policy.png](screenshots/extra/problem-01-no-scaling-policy.png)). The target tracking option had not been selected in the creation wizard.
Fix: we created the target tracking policy `ticket-cpu-50` (Average CPU, target 50, warmup 120 s) from the Automatic scaling tab and checked that group metrics collection was enabled.

**Problem 2: the hey load testing tool could not be downloaded.**
Diagnosis: `load-test.sh` stopped with `curl: (22) The requested URL returned error: 403`. The 403 came from the S3 link used to download the hey binary, not from our ALB (`curl` to the ALB returned "Ticket sale OK").
Fix: we installed Apache Bench (`sudo dnf install -y httpd-tools`) and ran the same load (40 concurrent users, 720 s) with `code/load-test-ab.sh`. The brief allows Apache Bench or hey.

**Problem 3: aborted test runs made the timeline confusing.**
Diagnosis: the first scale-out started only 28 s after the "LOAD START" in our result file, which is impossible because the alarm needs 3 minutes. The CloudShell screenshot showed two earlier ab runs (22:29:23 and 22:31:19) that we had stopped with Ctrl+C ([problem-02-aborted-ab-runs.png](screenshots/extra/problem-02-aborted-ab-runs.png)).
Fix: we used 22:29:23 as the real load start in our timing table and took all other times from the ASG activity and alarm histories instead of reading them off the graph.

**Problem 4: the wrong CPU metric was graphed.**
Diagnosis: the first graph showed `CPUCreditUsage`, which is not a percentage ([problem-03-wrong-cpu-metric.png](screenshots/extra/problem-03-wrong-cpu-metric.png)).
Fix: we removed it and added `CPUUtilization` (Average) for the Auto Scaling group, with the capacity metrics on the right Y axis.

## 9. Cost
- Estimated cost of running this design for one month: about **$36 at 1 instance**, about **$71 if 4 instances run all month** (us-east-1, 730 hours; t3.micro $0.0104/h, ALB $0.0225/h, public IPv4 $0.005/h, 8 GB EBS per instance; before LCU, data transfer and detailed monitoring charges).
- Actual cost incurred during the project: **USD 0.00** on the AWS bill for December 2026 (checked 3 Dec 2026 at 23:59 PKT, bill status Pending; see [cost-01-billing.png](screenshots/cost-01-billing.png)). AWS can take up to 24 hours to show new usage, so this may rise slightly. Our estimate from the activity history is under USD 0.20: about 2.7 instance-hours of t3.micro, about 2 hours of ALB and the public IPv4 addresses.
- One change that would reduce cost without hurting reliability: a Savings Plan for the always-on baseline instance, plus a scheduled action that scales out only around known sale times instead of keeping a larger minimum.

## 10. Cleanup
Resources were deleted in dependency order on 3 Dec 2026 (23:40 to 23:55 PKT): Auto Scaling group first (so it could not launch replacements), then the instances it terminated, the load balancer, the target group, the launch template, and finally the two security groups (`ticket-ec2-sg` before `ticket-alb-sg`, because it references it). The target tracking alarms were removed automatically with the policy.

![ASG deleted](screenshots/cleanup-01-asg.png)
*No Auto Scaling groups left in us-east-1 (the console shows the "Create Auto Scaling group" start page).*

![Instances terminated](screenshots/cleanup-02-instances.png)
*All four instances launched by ticket-asg (i-09a1…, i-0e68…, i-07f6…, i-07eb…) are Terminated.*

![ALB and target group deleted](screenshots/cleanup-03-alb-tg.png)
*ticket-alb deleted; the load balancer list is empty.*

![Target group deleted](screenshots/cleanup-03b-target-group.png)
*ticket-tg deleted; no target groups left in us-east-1.*

![Template and security groups deleted](screenshots/cleanup-04-lt-sg.png)
*ticket-lt deleted; no launch templates left in the region.*

![Security groups deleted](screenshots/cleanup-04b-security-groups.png)
*ticket-alb-sg and ticket-ec2-sg are gone; only the default VPC group and security groups from other work remain.*

## 11. Lessons learned
- **Do not rely on reactive scaling alone for a known spike.** Our group needed 9 minutes to reach full size. In production we would pre-scale with a scheduled action and keep target tracking as a safety net.
- **Size the fleet from measured data.** The load test showed about 20 requests/sec per t3.micro for this app. We would use that number to set max size, or choose a larger instance type.
- **Use a request-based metric as well as CPU,** so scaling starts when traffic arrives rather than after CPU is already saturated.
- **Make the instances start faster** with a pre-baked AMI or a warm pool.
- **Use timestamps from the source.** The activity history and alarm history gave exact times; reading times off a graph was misleading.
- **Infrastructure as code:** we would define the setup in CloudFormation or Terraform so the steps we missed in the console wizard (scaling policy, group metrics) cannot be forgotten, and deploy across at least 2 AZs with HTTPS on the ALB.

## 12. Individual contributions
| Member | What they built | Key commits or pull requests |
|---|---|---|
| Muhammad Ahmed Mirza (ahmedmirza1234) | Security groups, launch template, target group, ALB, Auto Scaling group and target tracking policy; Apache Bench load test; CloudWatch graphs and evidence collection; cleanup; report and diagram | Commits by ahmedmirza1234 adding `submission/` (report, screenshots, code, diagram) |
