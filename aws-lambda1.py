import boto3, json, datetime, os

sns = boto3.client("sns")
scheduler = boto3.client("scheduler")

SNS_TOPIC = "arn:aws:sns:us-east-1:514423426532:test-lambda-trigger"
LAMBDA2_ARN = "arn:aws:lambda:us-east-1:514423426532:function:Lambda-trigger-sns"
EVENTBRIDGE_RULE = "arn:aws:iam::514423426532:role/LambdaInvokeRole"

def lambda_handler(event, context):

    # send immediate mail
    sns.publish(
        TopicArn=SNS_TOPIC,
        Message="Lambda1 Triggered Successfully"
    )

    # schedule lambda2 for 2 minutes in future
    run_time = (datetime.datetime.utcnow() + datetime.timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%M:%S")

    scheduler.create_schedule(
        Name=f"schedule-{context.aws_request_id}",
        ScheduleExpression=f"at({run_time})",
        FlexibleTimeWindow={"Mode": "OFF"},
        Target={
            "Arn": LAMBDA2_ARN,
            "RoleArn": EVENTBRIDGE_RULE,
            "Input": json.dumps(event) # forward same payload
        }
    )

    return {
    "statusCode": 200,
    "body": json.dumps({
        "status": "OK",
        "lambda2_will_run_at": run_time,
        "message": "Hello from Lambda!"
    })
}

