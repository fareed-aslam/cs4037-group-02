# Group 02 Final Project Report

**Project 05 — Global Content Delivery, Fast Everywhere**

CS4037 — Introduction to Cloud Computing · FAST-NUCES · Individual project

## 1. Team

| Member | Roll No. | GitHub username | Section owned |
|---|---|---|---|
| Muhammad Fareed | 23I-2632 | fareed-aslam | All sections and project implementation |

## 2. Executive summary

I built GlobalLens Media, a static editorial site for a media brand whose overseas readers were experiencing slow page loads. Amazon CloudFront delivered the site over HTTPS from a private Amazon S3 origin. In five requests per endpoint at each test location, mean time to first byte for the HTML document was 80.5% lower through CloudFront in Karachi and 85.9% lower in Singapore.

## 3. Architecture

![AWS architecture for GlobalLens Media](diagrams/architecture.png)

*Figure 1. Deployed architecture showing the CloudFront cache, the private Sydney S3 origin, and the Karachi and Singapore test locations.*

The site uses HTML, CSS, JavaScript, and local images stored in the versioned `grp02-global-media-2026` bucket in Sydney (`ap-southeast-2`). Users reached the `grp02-media-cdn` distribution at `d25ktcj8ouyqup.cloudfront.net`. CloudFront redirected HTTP to HTTPS and resolved the root URL to `index.html`. An edge cache hit served the stored response. On an origin fetch, Origin Access Control (OAC) signed the request to the S3 REST endpoint.

The S3 REST endpoint supports OAC, so the bucket could keep Block Public Access enabled. The bucket policy grants `s3:GetObject` to the CloudFront service principal when the request comes from the designated distribution. An S3 website endpoint would be a CloudFront custom origin and would lack OAC support. The included policy replaces account and distribution identifiers with placeholders. [Bucket policy](code/bucket-policy.json) · [AWS guide to S3 origin access](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html)

### Route 53 design

![Proposed Route 53 custom-domain architecture](diagrams/route53-design.png)

*Figure 2. Proposed DNS and TLS configuration for a custom domain.*

The design uses a Route 53 public hosted zone with an A alias to the distribution and an AAAA alias if CloudFront IPv6 is enabled. The custom name would be added to CloudFront and covered by an AWS Certificate Manager certificate in `us-east-1`. Route 53 remained a design exercise. The deployment used the assigned CloudFront hostname, with no domain registration or hosted zone purchase. [Route 53 alias guide](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-to-cloudfront-distribution.html) · [CloudFront certificate requirements](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cnames-and-https-requirements.html)

## 4. Requirements and evidence

- [x] S3 static website with versioning and a bucket policy
  - [Bucket creation](screenshots/req-01-s3-bucket-created.png), [versioning enabled](screenshots/req-01-s3-versioning-enabled.png), [uploaded website objects](screenshots/req-01-s3-website-objects.png), [bucket policy](screenshots/req-01-bucket-policy.png), and [object versions](screenshots/req-01-s3-object-versions.png).
- [x] Direct bucket access blocked, so content is served only through CloudFront
  - [Block Public Access](screenshots/req-02-block-public-access.png), [anonymous S3 request denied](screenshots/req-02-direct-s3-access-denied.png), and [website served by CloudFront](screenshots/req-02-cloudfront-live-website.png).
- [x] Route 53 custom domain if the group has one, otherwise a documented design
  - [Proposed Route 53 design](diagrams/route53-design.png).
- [x] Latency measured before and after CloudFront, from at least two locations
  - [Karachi direct S3](screenshots/req-04-karachi-before.png), [Karachi CloudFront](screenshots/req-04-karachi-after.png), [Singapore test zone](screenshots/req-04-singapore-region.png), [Singapore direct S3](screenshots/req-04-singapore-before.png), and [Singapore CloudFront](screenshots/req-04-singapore-after.png).
- [x] A cache invalidation demonstration
  - [Version 1.0](screenshots/req-05-website-version-1.png), [updated object upload](screenshots/req-05-updated-file-upload.png), [invalidation request in progress](screenshots/req-05-invalidation-in-progress.png), and [version 2.0](screenshots/req-05-website-version-2.png). The archive has no screenshot of the invalidation's `Completed` status.

## 5. Implementation steps

### Step 1 — Configure the AWS budget

I created `grp02-budget` before deploying the workload. The console shows a USD 1.00 budget and an actual-cost notification threshold of USD 0.01. [Alert settings](screenshots/cost-05-budget-status.png)

![AWS confirms creation of grp02-budget](screenshots/00-budget-alert.png)

*Figure 3. AWS Budgets confirms creation of the project budget.*

### Step 2 — Create the S3 bucket and enable versioning

I created `grp02-global-media-2026` in Sydney and enabled versioning so an earlier revision of `index.html` could be recovered. [Bucket creation](screenshots/req-01-s3-bucket-created.png)

![Sydney bucket properties showing versioning enabled](screenshots/req-01-s3-versioning-enabled.png)

*Figure 4. S3 bucket properties show the Sydney region and enabled versioning.*

### Step 3 — Upload the site

I uploaded `index.html`, `style.css`, `script.js`, and seven image files. The landing page and all local assets are in the [website source](code/website/index.html).

![Successful upload of GlobalLens Media website files](screenshots/req-01-upload-success.png)

*Figure 5. S3 reports successful upload of ten website files.*

### Step 4 — Configure CloudFront and secure the origin

I selected the regional S3 REST endpoint, configured OAC and the restricted bucket policy, and kept Block Public Access enabled. I configured the default root object and enabled HTTPS redirection on the default cache behavior. [Distribution setup review](screenshots/req-02-cloudfront-review.png) · [Default root object](screenshots/req-02-default-root-object.png) · [HTTPS and cache settings](screenshots/req-02-cache-and-https-settings.png)

![CloudFront origin setup pointing to the regional S3 endpoint](screenshots/req-02-cloudfront-origin-settings.png)

*Figure 6. CloudFront uses the regional S3 bucket endpoint as its origin.*

### Step 5 — Verify public delivery and private origin access

An anonymous request to the S3 object URL returned `AccessDenied`. The CloudFront URL displayed the website. For the timing baseline, a temporary presigned URL authorized a direct S3 read while public access remained blocked. [CloudFront website](screenshots/req-02-cloudfront-live-website.png) · [Presigned URL creation](screenshots/req-04-s3-direct-baseline1.png)

![S3 denies an anonymous request to index.html](screenshots/req-02-direct-s3-access-denied.png)

*Figure 7. The S3 REST endpoint rejects an unsigned browser request.*

### Step 6 — Measure response times from two locations

I ran the Karachi tests with `curl.exe` in Windows PowerShell and the Singapore tests with `curl` in Google Cloud Shell. The Google metadata response identified the Singapore VM zone as `asia-southeast1-b`. The timing samples are summarized in Section 6.

![Google metadata response identifies the Singapore test zone](screenshots/req-04-singapore-region.png)

*Figure 8. The Google Cloud Shell metadata response shows zone `asia-southeast1-b`.*

### Step 7 — Update the website and request invalidation

I uploaded the updated `index.html` to the same S3 key. The browser still showed the earlier version during the demonstration, so I requested a CloudFront invalidation for `/*`. I subsequently observed version 2.0. The console capture records submission with status `In progress`, and the version 2.0 capture shows the updated page with the address bar cropped. [Version 1.0](screenshots/req-05-website-version-1.png) · [Updated upload](screenshots/req-05-updated-file-upload.png)

![CloudFront accepts the wildcard invalidation request](screenshots/req-05-invalidation-in-progress.png)

*Figure 9. CloudFront accepted the `/*` invalidation. Its status was `In progress` at capture.*

![The GlobalLens Media banner displays version 2.0](screenshots/req-05-website-version-2.png)

*Figure 10. The updated GlobalLens Media banner displays version 2.0.*

## 6. Testing and results

I issued five HTTP GET requests per endpoint in each location, measuring time to first byte (TTFB) and total response time with curl. Each of the 20 requests returned HTTP 200. Both endpoints served `index.html` over HTTPS. These measurements cover the HTML request only. Browser rendering and the loading of CSS, JavaScript, and images were outside the test.

| Location | Metric | Mean via direct S3 (ms) | Mean via CloudFront (ms) | Reduction |
|---|---|---:|---:|---:|
| Karachi | TTFB | 1,039.65 | 202.97 | 80.48% |
| Karachi | Total response time | 1,040.92 | 206.77 | 80.14% |
| Singapore | TTFB | 324.41 | 45.80 | 85.88% |
| Singapore | Total response time | 324.59 | 45.87 | 85.87% |

The means use all five observations in each set. Reductions use `100 × (S3 mean − CloudFront mean) / S3 mean`, calculated before rounding. [Raw timings and screenshot references](code/latency-results.csv)

The Singapore direct-S3 baseline was collected after the distribution had been deployed. It represents the direct origin path and was collected separately from the CloudFront path. The invalidation demonstration occurred between the Karachi and Singapore test sessions, so the locations used different versions of `index.html`. The Singapore CloudFront run also issued an unmeasured warm-up request before the five timed requests. These factors limit comparisons between the locations and generalization to cold-cache requests. [Karachi S3](screenshots/req-04-karachi-before.png) · [Karachi CloudFront](screenshots/req-04-karachi-after.png) · [Singapore S3](screenshots/req-04-singapore-before.png) · [Singapore CloudFront](screenshots/req-04-singapore-after.png)

Separate header captures show a CloudFront miss and a Singapore cache hit. The Singapore response reported edge location `SIN2-P2` and `Age: 56`, the age of that cached response at capture. The timing runs did not record the cache status of each sample. [Cache miss](screenshots/req-04-cache-miss.png) · [Singapore cache hit](screenshots/req-04-singapore-cache-hit.png)

## 7. Defend It

> What is cached at the edge and for how long, and how would you push an urgent fix to every user immediately?

CloudFront can cache successful responses for the site's HTML, CSS, JavaScript, and images under the default behavior. A cache hit serves a fresh response already stored for the relevant cache key. A miss may be satisfied by another CloudFront cache layer or require a signed fetch from S3. The console shows a truncated managed cache policy name, and the deployment diagram identifies it as `CachingOptimized`. AWS publishes a minimum TTL of 1 second, a default TTL of 86,400 seconds (24 hours), and a maximum TTL of 31,536,000 seconds (365 days) for that policy. The project evidence does not include an exported policy ID or per-object cache metadata. [Default behavior screenshot](screenshots/req-02-cache-and-https-settings.png) · [Deployment diagram](diagrams/architecture.png) · [AWS managed cache policy settings](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-managed-cache-policies.html)

TTL controls how long a response can be treated as fresh. With no origin freshness directive, CloudFront applies the default TTL. Origin `Cache-Control: s-maxage` can set a freshness period for shared caches, while `max-age` applies to browsers and can also govern CloudFront when `s-maxage` is absent. CloudFront applies the policy's TTL bounds. With this policy the 1-second minimum can apply even to `no-cache` or `no-store` responses. An edge may evict an object before its TTL expires. [AWS cache expiration rules](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html)

For an urgent fix, I would upload updated assets under versioned filenames, then upload the HTML that references them. I would invalidate the changed HTML paths, including `/` and `/index.html` if both URLs are in use, and wait for completion while checking the new response from multiple locations. Versioned filenames also work around existing browser caches for assets as soon as the updated HTML loads. Invalidation takes time to propagate and cannot purge browser caches or already-open pages. For future releases, I would give HTML a short browser cache lifetime and use long lifetimes for fingerprinted static assets. [AWS invalidation and versioned filenames](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Invalidation.html)

## 8. What went wrong

**AWS CloudShell.** The AWS Free Plan limited the project to the Sydney region. When I tried to create an AWS CloudShell environment, AWS reported that account verification was in progress. Retrying produced the same block. I switched to Google Cloud Shell and checked its zone with the Google metadata endpoint before collecting the second set of timings. The archive contains the successful alternative, with no screenshot of the AWS verification error. [Verified Singapore environment](screenshots/req-04-singapore-region.png)

**Presigned URL in Windows CMD.** CMD treated unquoted ampersands in the signed query string as command separators, so the request failed to use the complete URL. I switched to PowerShell, stored the URL as a single string, and passed it to `curl.exe` as one argument. The archive contains the working timing run. [PowerShell results](screenshots/req-04-karachi-before.png)

## 9. Cost

**Reported project cost.** Cost Explorer displayed approximately USD 0.00 at the time of inspection. The Free Plan screen also showed USD 0.00 due and stated that Free Tier credits covered usage. The captures do not isolate the amount of credits attributable to this project. [Cost Explorer overview](screenshots/cost-01-billing-dashboard.png) · [Service breakdown](screenshots/cost-02-service-wise-charges.png) · [Free Plan usage](screenshots/cost-03-free-tier-usage.png) · [Budget status](screenshots/cost-04-budget-status.png)

**One-month operating estimate.** Assume 0.1 GB in S3 Standard in Sydney, including retained versions, 100,000 CloudFront HTTPS requests, and 10 GB of transfer to viewers. Assume 10,000 S3 GETs for origin fetches, 100 S3 PUT or LIST requests, and 10 invalidation paths. This scenario uses the CloudFront pay-as-you-go allowances and assumes they are available at the account level. It excludes tax, credits, and unrelated services. [AWS Sydney S3 price list](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/ap-southeast-2/index.json) · [AWS CloudFront pay-as-you-go pricing](https://aws.amazon.com/cloudfront/pricing/pay-as-you-go/)

| Charge | Monthly calculation | USD |
|---|---|---:|
| S3 Standard storage | 0.1 GB-month × $0.025 per GB-month | $0.00250 |
| S3 GETs | 10,000 ÷ 10,000 × $0.0044 | $0.00440 |
| S3 PUT or LIST requests | 100 ÷ 1,000 × $0.0055 | $0.00055 |
| CloudFront viewer transfer and HTTPS requests | Within 1 TB and 10 million requests per month | $0.00000 |
| S3 transfer to CloudFront | No AWS origin transfer charge | $0.00000 |
| CloudFront invalidation | 10 paths within the first 1,000 at no charge | $0.00000 |
| **Total before rounding** | **Approximately USD 0.01 per month** | **$0.00745** |

**Cost reduction.** Set an S3 lifecycle rule for noncurrent versions with a defined rollback window. Retaining recent releases protects rollback capability while the rule removes older versions that would otherwise accumulate storage charges.

## 10. Cleanup

| Order | Verified console evidence |
|---|---|
| 1 | [CloudFront distribution disabled](screenshots/cleanup-01-cloudfront-disabled.png) |
| 2 | [CloudFront distribution deleted](screenshots/cleanup-02-cloudfront-deleted.png) |
| 3 | [Origin Access Control deleted](screenshots/cleanup-03-oac-deleted.png) |
| 4 | [Versioned S3 bucket emptied](screenshots/cleanup-04-s3-emptied.png) |
| 5 | [S3 bucket deleted](screenshots/cleanup-05-s3-deleted.png) |

The console captures corroborate removal of the delivery workload. The archive does not show whether `grp02-budget` was deleted. Route 53 was documented only.

## 11. Lessons learned

- Keep the origin private and test the public CDN URL and unsigned origin URL independently.
- For a production benchmark, keep the object version, request options, and sample counts consistent across locations. Record cache status for each request, measure cold and warm runs separately, and add a browser-level page-load test.
- Publish fingerprinted assets ahead of HTML updates and verify release content at more than one edge location. Record both the invalidation completion state and the new version at the public URL.

## 12. Individual contributions

| Member | What they built | Key commits or pull requests |
|---|---|---|
| Muhammad Fareed | Built the GlobalLens Media site, configured S3 and CloudFront, wrote the restricted bucket policy, designed the Route 53 option, collected the Karachi and Singapore measurements, demonstrated invalidation, reviewed costs, removed the workload, and assembled the submission evidence. | [Initial repository setup](https://github.com/fareed-aslam/cs4037-group-02/commit/90e65af551d8b0cdf4feca4df82d42bf2004dec5). The inspected history contains only the setup commit. Implementation commit links are pending. |

### Pre-submission review

The evidence archive covers 30 of the 31 screenshot checklist items. The saved invalidation console capture shows `In progress`. The five cleanup screenshots cover the deployed resources. The archive does not confirm removal of the AWS Budget.

The final changes are local on `project-setup`, and the implementation has not been merged into `main`. Repository privacy, instructor collaborator access, the link opening from the instructor's account, and oral defence readiness still need confirmation against the [instructor's pre-submission checklist](../docs/PRE-SUBMISSION-CHECKLIST.md).
