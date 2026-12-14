import os
import json
import boto3
import uuid
from datetime import datetime, timezone

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['TABLE_NAME'])


def lambda_handler(event, context):
    # Read incoming feedback
    try:
        body = json.loads(event.get('body') or '{}')
        name = body.get('name', '').strip() or 'Anonymous'
        category = body.get('category', '').strip()
        message = body.get('message', '').strip()
    except (ValueError, TypeError, AttributeError):
        return response(400, False, 'Invalid input.')

    # Validate required fields
    if not category or not message:
        return response(400, False,
                        'Category and message are required.')

    # Create feedback record
    item = {
        'feedbackId': str(uuid.uuid4()),
        'name': name,
        'category': category,
        'message': message,
        'timestamp': datetime.now(timezone.utc).isoformat()
    }

    # Save to DynamoDB
    try:
        table.put_item(Item=item)
    except Exception as e:
        print(str(e))
        return response(500, False, 'Failed to save feedback.')

    return response(201, True, 'Feedback submitted.')


def response(status, success, message):
    return {
        'statusCode': status,
        'headers': {
            'Content-Type': 'application/json'
        },
        'body': json.dumps({
            'success': success,
            'message': message
        })
    }
