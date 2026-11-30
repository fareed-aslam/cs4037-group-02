"""PUT /items/{id}: update selected note fields."""

import json
import logging
import os
from datetime import datetime, timezone

import boto3


logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])


def response(status, body):
    return {"statusCode": status, "headers": {"content-type": "application/json"}, "body": json.dumps(body)}


def handler(event, context):
    item_id = (event.get("pathParameters") or {}).get("id")
    if not item_id:
        return response(400, {"error": "Missing item id"})
    try:
        data = json.loads(event.get("body") or "")
    except (json.JSONDecodeError, TypeError):
        logger.error("Rejected update request: invalid JSON body")
        return response(400, {"error": "Body must be valid JSON"})
    if not isinstance(data, dict) or not data or set(data) - {"title", "description"}:
        return response(400, {"error": "Provide title and/or description only"})
    if "title" in data and (not isinstance(data["title"], str) or not 1 <= len(data["title"].strip()) <= 100):
        return response(400, {"error": "title must contain 1 to 100 characters"})
    if "description" in data and (not isinstance(data["description"], str) or len(data["description"]) > 500):
        return response(400, {"error": "description must be at most 500 characters"})

    values = {":now": datetime.now(timezone.utc).isoformat()}
    names = {"#updated": "updatedAt"}
    changes = ["#updated = :now"]
    if "title" in data:
        names["#title"] = "title"
        values[":title"] = data["title"].strip()
        changes.append("#title = :title")
    if "description" in data:
        names["#description"] = "description"
        values[":description"] = data["description"]
        changes.append("#description = :description")
    try:
        result = table.update_item(
            Key={"id": item_id},
            UpdateExpression="SET " + ", ".join(changes),
            ConditionExpression="attribute_exists(id)",
            ExpressionAttributeNames=names,
            ExpressionAttributeValues=values,
            ReturnValues="ALL_NEW",
        )
    except table.meta.client.exceptions.ConditionalCheckFailedException:
        return response(404, {"error": "Item not found"})
    logger.info("Updated item %s", item_id)
    return response(200, result["Attributes"])
