import json
import boto3
sns = boto3.client('sns')
TOPIC_ARN = "arn:aws:sns:us-east-1:514423426532:test-lambda-trigger"

def lambda_handler(event, context):
    # TODO implement
    message = f"Lambda triggered successfully. Input: {event}"
    sns.publish(TopicArn=TOPIC_ARN, Message=message)
    return {"status":"ok"}
