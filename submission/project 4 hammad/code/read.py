"""GET /items/{id}: read one demonstration note."""

import json
import logging
import os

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
    item = table.get_item(Key={"id": item_id}).get("Item")
    if item is None:
        logger.info("Item %s was not found", item_id)
        return response(404, {"error": "Item not found"})
    return response(200, item)
