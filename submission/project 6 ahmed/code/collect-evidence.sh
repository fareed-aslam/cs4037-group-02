#!/bin/bash
# Run in CloudShell (us-east-1) after scale in, BEFORE cleanup
aws autoscaling describe-scaling-activities --auto-scaling-group-name ticket-asg \
  --query 'Activities[].[StartTime,EndTime,StatusCode,Description]' --output table | tee scaling-activities.txt
aws autoscaling describe-policies --auto-scaling-group-name ticket-asg > scaling-policy.json
