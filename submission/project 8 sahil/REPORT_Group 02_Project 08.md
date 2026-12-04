# Group 02 — Project 08: Storage Tiering and Data Lifecycle Strategy

**Course:** CS4037 — Introduction to Cloud Computing  
**Member:** Sahil Latif | **Roll number:** 23i-0763 
**AWS services:** Amazon S3, S3 Glacier, EBS, EFS and EC2  
**Region:** US East (N. Virginia)

## 1. Client brief

A media company needs to reduce its growing storage costs without losing its data. I implemented S3 lifecycle rules to move older media into cheaper storage classes, enabled versioning for object recovery, restored an EBS volume in another Availability Zone, and used EFS to share files between two EC2 instances.

## 2. Architecture

![Storage architecture](diagrams/architecture.svg)

S3 stores media objects and manages their lifecycle. The two EC2 instances are used to demonstrate EBS snapshot recovery across Availability Zones and access to a common EFS filesystem.

## 3. Requirements and evidence

### Requirement 01 — S3 lifecycle policy

- [x] S3 lifecycle policy moving data across storage classes, with justified timings.

I created an S3 bucket, uploaded sample media files and configured a lifecycle rule. The planned transitions were:

| Object age | Storage class | Reason |
|---|---|---|
| Day 0 | S3 Standard | New media is frequently accessed for editing and publishing. |
| Day 30 | S3 Standard-IA | Completed projects are accessed less often but may still need quick retrieval. |
| Day 90 | S3 Glacier Flexible Retrieval | Older projects are rarely needed and can tolerate a restore delay. |
| Day 365 | S3 Glacier Deep Archive | Long-term media archives need preservation rather than immediate access. |

No automatic deletion is proposed because the client wants to retain its data. The lab demonstrates the lifecycle configuration, not the actual passage of 30, 90 or 365 days. Confirm the timings above against the transition screenshot before submission.

![Lifecycle transitions](screenshots/req-01-lifecycle-transitions.png)

**Additional evidence:** [Bucket creation](screenshots/req-01-s3-bucket-created.png) · [Uploaded objects](screenshots/req-01-sample-objects-uploaded.png) · [Lifecycle rule](screenshots/req-01-lifecycle-rule-created.png)

**Policy:** [lifecycle-policy.json](code/lifecycle-policy.json)

### Requirement 02 — S3 versioning and object recovery

- [x] Versioning enabled, and an overwritten or deleted object recovered.

I enabled versioning on the bucket, uploaded a test file and checked its version history. I then deleted the object. S3 created a delete marker rather than permanently removing the stored versions. Removing the delete marker made the object accessible again. This demonstrates how versioning protects against accidental deletion.

![Recovered object](screenshots/req-02-object-recoverd.png)

**Additional evidence:** [Versioning enabled](screenshots/req-02-versioning-enabled.png) · [File uploaded](screenshots/req-02-new-file-uploaded.png) · [Original data](screenshots/req-02-file-original-data.png) · [Version history](screenshots/req-02-object-version-history.png) · [Deleted object](screenshots/req-02-object-deleted.png) · [Delete marker](screenshots/req-02-delete-marker.png)

### Requirement 03 — EBS snapshot and cross-AZ restoration

- [x] An EBS volume snapshotted and restored in a different Availability Zone.

I created an EBS volume, attached it to the first EC2 instance and wrote sample data to it. I created a snapshot of the volume and used it to create a new volume in a different Availability Zone. After attaching the restored volume to the second EC2 instance, I mounted it and accessed the saved data without formatting the volume again.

EBS volumes belong to a single Availability Zone, but snapshots can be used to restore volumes in other Availability Zones within the same region.

![Original and restored volumes in different AZs](screenshots/req-03-cross-az-volumes.png)

![Restored data](screenshots/req-03-restore-data-in-different-az.png)

**Additional evidence:** [Volume creation](screenshots/req-03-ebs-created.png) · [Original data](screenshots/req-03-writing-data-in-volume-ec2-a.png) · [Snapshot creation](screenshots/req-03-snapshot-created.png) · [Restored volume creation](screenshots/req-03-restored-volume-created.png) · [Running EC2 instances](screenshots/03-ec2-instances-running.png)

**Commands:** [ebs-commands.sh](code/ebs-commands.sh)

### Requirement 04 — EFS shared storage

- [x] EFS mounted on two EC2 instances, with a file written on one and visible on the other.

I created an EFS filesystem and mounted it at `/mnt/shared` on two EC2 instances. I created a file on Instance A and accessed it from Instance B. I then modified the file from Instance B and checked the updated contents on Instance A. Both instances were working with the same file rather than separate copies.

![EFS mounted](screenshots/req-04-efs-mounted.png)

![Shared file verification](screenshots/req-04-bidirectional-file-sharing.png)

**Additional evidence:** [EFS creation](screenshots/req-04-efs-created.png) · [Security group](screenshots/02-secuirity-group-created.png) · [Instance A write](screenshots/req-04-instance-a-write.png) · [Instance B read](screenshots/req-04-instance-b-read.png) · [Instance B write](screenshots/req-04-instance-b-write.png)

**Commands:** [efs-commands.sh](code/efs-commands.sh)

### Requirement 05 — Storage comparison

- [x] A comparison table of when to use each storage option.

| Storage option | Type | When to use | Main consideration |
|---|---|---|---|
| S3 Standard | Object | Active videos, images and frequently accessed files | Immediate access; higher storage cost than archive tiers |
| S3 Standard-IA | Object | Occasionally accessed completed projects | Lower storage cost; retrieval charges |
| S3 Glacier Instant Retrieval | Object | Rarely accessed media requiring instant access | Retrieval charges |
| S3 Glacier Flexible Retrieval | Object | Older media and backups | Restore required; minutes to hours |
| S3 Glacier Deep Archive | Object | Long-term preservation | Lowest storage rate among these S3 classes; restore takes hours |
| EBS | Block | EC2 disks, operating systems and databases | Volume is tied to one Availability Zone |
| EBS snapshot | Backup | Recovery of an EBS volume | A new volume must be restored from the snapshot |
| EFS | Shared file | Files accessed by multiple EC2 instances | Shared filesystem over NFS; usage-based storage charges |

## 4. Testing results

| Test | Result | Evidence |
|---|---|---|
| S3 lifecycle | Rule configured | [Transitions](screenshots/req-01-lifecycle-transitions.png) |
| S3 recovery | Deleted object recovered | [Recovered object](screenshots/req-02-object-recoverd.png) |
| EBS recovery | Data restored in a different AZ | [Restored data](screenshots/req-03-restore-data-in-different-az.png) |
| EFS shared read/write | File created on one instance and modified on the other | [Shared file](screenshots/req-04-bidirectional-file-sharing.png) |


## 5. Defend It

> Take one dataset and justify its access pattern, retention period, and tiering plan from a cost point of view.

I chose a dataset of 1,000 GB of video footage from a media production company. During the first month, the footage is actively edited and reviewed, so S3 Standard is appropriate. After 30 days, the project is usually complete, making Standard-IA a better choice. After 90 days, the files are rarely requested and can be moved to Glacier Flexible Retrieval. After one year, the footage can move to Deep Archive for long-term preservation.

I propose retaining the footage for at least seven years, subject to the company's contracts and retention requirements. This is a business assumption, not a specified legal requirement. Automatic deletion is disabled in the proposed plan to prevent loss of important media.

### Cost comparison

Using illustrative US East storage rates for a fixed 1,000 GB dataset:

| Storage class | Cost per GB/month | Monthly cost |
|---|---:|---:|
| S3 Standard | $0.023 | $23.00 |
| S3 Standard-IA | $0.0125 | $12.50 |
| Glacier Flexible Retrieval | $0.0036 | $3.60 |
| Glacier Deep Archive | $0.00099 | $0.99 |

Keeping the dataset in S3 Standard for one year costs about $276. With the planned 30/90/365-day lifecycle, first-year storage costs are approximately $79.89, a saving of about 71%. The Deep Archive rate applies from day 365 onward. These estimates exclude requests, retrieval, versioning overhead and transition charges; they are not actual lab charges. [AWS S3 pricing](https://aws.amazon.com/s3/pricing/).

## 6. Cost watch and cleanup

I created an AWS budget alert before provisioning resources and kept the test data small. [Budget screenshot](screenshots/01-budget.png). Actual billing: 0. [End Cost](screenshots/01-cost-at-the-end.png)

I deleted the EFS filesystem, terminated the EC2 instances, deleted the EBS volumes and removed the S3 bucket after completing the demonstrations. The cleanup screenshots are linked below.

| Resource | Cleanup status | Evidence |
|---|---|---|
| EFS filesystem | Deleted | [EFS deletion](screenshots/00-efs-deleted.png) |
| EC2 instances | Terminated | [EC2 termination](screenshots/00-ec2-deleted.png) |
| EBS volumes | Deleted | [EBS deletion](screenshots/00-ebs-deleted.png) |
| S3 bucket | Deleted | [S3 bucket deletion](screenshots/00-s3-bucket-deleted.png) |

![EFS cleanup](screenshots/00-efs-deleted.png)

![EC2 cleanup](screenshots/00-ec2-deleted.png)

![EBS cleanup](screenshots/00-ebs-deleted.png)

![S3 cleanup](screenshots/00-s3-bucket-deleted.png)

EBS snapshot deletion and any remaining project-specific resources still need to be verified separately. The screenshots above are referenced as cleanup evidence; actual final charges have not been recorded.

## 7. Key learning and individual contribution

I learned that choosing storage depends on how often the data is accessed, how quickly it must be retrieved, and how long it needs to be retained. S3 lifecycle rules reduce archive costs, versioning and EBS snapshots help recover data, and EFS allows multiple instances to share the same files.