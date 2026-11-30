"""DELETE /items/{id}: delete one demonstration note."""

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
    try:
        table.delete_item(Key={"id": item_id}, ConditionExpression="attribute_exists(id)")
    except table.meta.client.exceptions.ConditionalCheckFailedException:
        return response(404, {"error": "Item not found"})
    logger.info("Deleted item %s", item_id)
    return response(200, {"deleted": item_id})
