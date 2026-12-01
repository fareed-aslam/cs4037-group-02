"""POST /items: create a small demonstration note."""

import json
import logging
import os
from datetime import datetime, timezone
from uuid import uuid4

import boto3


logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])


def response(status, body):
    return {"statusCode": status, "headers": {"content-type": "application/json"}, "body": json.dumps(body)}


def handler(event, context):
    try:
        data = json.loads(event.get("body") or "")
    except (json.JSONDecodeError, TypeError):
        logger.error("Rejected create request: invalid JSON body")
        return response(400, {"error": "Body must be valid JSON"})

    if not isinstance(data, dict):
        return response(400, {"error": "Body must be a JSON object"})
    title = data.get("title")
    description = data.get("description", "")
    if not isinstance(title, str) or not 1 <= len(title.strip()) <= 100:
        return response(400, {"error": "title must contain 1 to 100 characters"})
    if not isinstance(description, str) or len(description) > 500:
        return response(400, {"error": "description must be at most 500 characters"})

    item = {
        "id": str(uuid4()),
        "title": title.strip(),
        "description": description,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    table.put_item(Item=item, ConditionExpression="attribute_not_exists(id)")
    logger.info("Created item %s", item["id"])
    return response(201, item)
