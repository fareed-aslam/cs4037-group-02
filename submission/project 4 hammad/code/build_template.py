"""Build the CloudFormation template with four inline Python Lambda handlers."""

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
OPERATIONS = {
    "create": ("POST /items", "dynamodb:PutItem"),
    "read": ("GET /items/{id}", "dynamodb:GetItem"),
    "update": ("PUT /items/{id}", "dynamodb:UpdateItem"),
    "delete": ("DELETE /items/{id}", "dynamodb:DeleteItem"),
}


def sub(value):
    return {"Fn::Sub": value}


def ref(value):
    return {"Ref": value}


def attr(resource, name):
    return {"Fn::GetAtt": [resource, name]}


def context(why, must):
    return {"com.aws.cloudformation.Context": {"why": why, "must": must}}


def build():
    resources = {
        "ItemsTable": {
            "Type": "AWS::DynamoDB::Table",
            "DeletionPolicy": "Delete",
            "UpdateReplacePolicy": "Delete",
            "Metadata": context(
                "Disposable course demonstration data; on-demand billing avoids idle capacity.",
                ["Name starts grp02 via stack name", "Capture evidence before deleting stack"],
            ),
            "Properties": {
                "TableName": sub("${AWS::StackName}-items"),
                "BillingMode": "PAY_PER_REQUEST",
                "AttributeDefinitions": [{"AttributeName": "id", "AttributeType": "S"}],
                "KeySchema": [{"AttributeName": "id", "KeyType": "HASH"}],
                "Tags": [{"Key": "Project", "Value": "grp02-task04"}],
            },
        },
        "HttpApi": {
            "Type": "AWS::ApiGatewayV2::Api",
            "Metadata": context("Low-cost HTTP front door for the four Lambda functions.", ["Demo endpoint is public and short lived"]),
            "Properties": {
                "Name": sub("${AWS::StackName}-api"),
                "ProtocolType": "HTTP",
                "DisableExecuteApiEndpoint": False,
                "Tags": {"Project": "grp02-task04"},
            },
        },
        "DefaultStage": {
            "Type": "AWS::ApiGatewayV2::Stage",
            "Metadata": context("Auto-deploys route changes and limits accidental traffic.", ["Throttle the public demo API"]),
            "Properties": {
                "ApiId": ref("HttpApi"),
                "StageName": "$default",
                "AutoDeploy": True,
                "DefaultRouteSettings": {"ThrottlingRateLimit": 5, "ThrottlingBurstLimit": 10},
                "Tags": {"Project": "grp02-task04"},
            },
        },
    }

    for operation, (route_key, action) in OPERATIONS.items():
        prefix = operation.capitalize()
        log_name = f"{prefix}LogGroup"
        role_name = f"{prefix}Role"
        function_name = f"{prefix}Function"
        integration_name = f"{prefix}Integration"
        route_name = f"{prefix}Route"
        permission_name = f"{prefix}Permission"

        resources[log_name] = {
            "Type": "AWS::Logs::LogGroup",
            "Metadata": context("Stores Lambda evidence briefly to control cost.", ["Retain logs for one day"]),
            "Properties": {
                "LogGroupName": sub(f"/aws/lambda/${{AWS::StackName}}-{operation}"),
                "RetentionInDays": 1,
                "Tags": [{"Key": "Project", "Value": "grp02-task04"}],
            },
        }
        resources[role_name] = {
            "Type": "AWS::IAM::Role",
            "Metadata": context(
                f"Dedicated {operation} role prevents a handler from using another CRUD action.",
                ["Only this table and this function's log group may be accessed"],
            ),
            "Properties": {
                "RoleName": sub(f"${{AWS::StackName}}-{operation}-role"),
                "AssumeRolePolicyDocument": {
                    "Version": "2012-10-17",
                    "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}],
                },
                "Policies": [{
                    "PolicyName": "OnlyRequiredActions",
                    "PolicyDocument": {
                        "Version": "2012-10-17",
                        "Statement": [
                            {"Effect": "Allow", "Action": ["logs:CreateLogStream", "logs:PutLogEvents"], "Resource": attr(log_name, "Arn")},
                            {"Effect": "Allow", "Action": action, "Resource": attr("ItemsTable", "Arn")},
                        ],
                    },
                }],
                "Tags": [{"Key": "Project", "Value": "grp02-task04"}],
            },
        }
        resources[function_name] = {
            "Type": "AWS::Lambda::Function",
            "Metadata": context(f"Handles only {route_key} with a separate least-privilege role.", ["No secrets or personal data in code or logs"]),
            "Properties": {
                "FunctionName": sub(f"${{AWS::StackName}}-{operation}"),
                "Runtime": "python3.12",
                "Handler": "index.handler",
                "Role": attr(role_name, "Arn"),
                "Timeout": 5,
                "MemorySize": 128,
                "Environment": {"Variables": {"TABLE_NAME": ref("ItemsTable")}},
                "Code": {"ZipFile": (HERE / f"{operation}.py").read_text(encoding="utf-8")},
                "Tags": [{"Key": "Project", "Value": "grp02-task04"}],
            },
        }
        resources[integration_name] = {
            "Type": "AWS::ApiGatewayV2::Integration",
            "Properties": {
                "ApiId": ref("HttpApi"),
                "IntegrationType": "AWS_PROXY",
                "IntegrationMethod": "POST",
                "IntegrationUri": attr(function_name, "Arn"),
                "PayloadFormatVersion": "2.0",
            },
        }
        resources[route_name] = {
            "Type": "AWS::ApiGatewayV2::Route",
            "Properties": {
                "ApiId": ref("HttpApi"),
                "RouteKey": route_key,
                "AuthorizationType": "NONE",
                "Target": {"Fn::Join": ["", ["integrations/", ref(integration_name)]]},
            },
        }
        resources[permission_name] = {
            "Type": "AWS::Lambda::Permission",
            "Properties": {
                "Action": "lambda:InvokeFunction",
                "FunctionName": ref(function_name),
                "Principal": "apigateway.amazonaws.com",
                "SourceArn": sub("arn:${AWS::Partition}:execute-api:${AWS::Region}:${AWS::AccountId}:${HttpApi}/*/*"),
            },
        }

    return {
        "AWSTemplateFormatVersion": "2010-09-09",
        "Description": "Group 02 Task 4 notes API - four scoped Python functions, HTTP API and disposable DynamoDB table.",
        "Metadata": {
            "AWSToolsMetrics": {"AWSAgentToolkit": "aws-cloudformation@3"},
            "com.aws.cloudformation.Context": {
                "arch": "HTTP API -> four Python Lambda functions -> one DynamoDB table",
                "must": ["Deploy as grp02-task04", "Set a budget before deployment", "Capture evidence then delete the stack"],
            },
        },
        "Resources": resources,
        "Outputs": {
            "ApiEndpoint": {"Value": attr("HttpApi", "ApiEndpoint")},
            "TableName": {"Value": ref("ItemsTable")},
        },
    }


def main():
    template = build()
    target = HERE / "template.json"
    target.write_text(json.dumps(template, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {target.name} with {len(template['Resources'])} resources")


if __name__ == "__main__":
    main()
