import boto3, json, datetime

sns = boto3.client("sns")
scheduler = boto3.client("scheduler")
sso_admin = boto3.client("sso-admin")

SNS_TOPIC = "arn:aws:sns:us-east-1:<your-account-id>:test-lambda-trigger"
LAMBDA2_ARN = "arn:aws:lambda:us-east-1:<your-account-id>:function:Lambda2-trigger-sns"
EVENTBRIDGE_LAMBDAINVOKE_ROLE = "arn:aws:iam::<your-account-id>:role/EventBridgeInvokeLambdaRole"

def lambda_handler(event, context):

    instance_arn       = event["instance_arn"]
    account_id         = event["account_id"]
    permission_set_arn = event["permission_set_arn"]
    principal_type     = event["principal_type"]     # USER/GROUP
    principal_id       = event["principal_id"]

    ### STEP-1: Create Account Assignment immediately
    sso_admin.create_account_assignment(
        InstanceArn=instance_arn,
        PermissionSetArn=permission_set_arn,
        PrincipalType=principal_type,
        PrincipalId=principal_id,
        TargetId=account_id,
        TargetType="AWS_ACCOUNT"
    )

    ### STEP-2: Send notification
    sns.publish(
        TopicArn=SNS_TOPIC,
        Message=f"Access granted for Principal {principal_id} on account {account_id}"
    )

    ### STEP-3: Schedule Lambda2 to revoke after 1 hour
    run_time = (datetime.datetime.utcnow() + datetime.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%S")

    scheduler.create_schedule(
        Name=f"schedule-{context.aws_request_id}",
        ScheduleExpression=f"at({run_time})",
        FlexibleTimeWindow={"Mode": "OFF"},
        Target={
            "Arn": LAMBDA2_ARN,
            "RoleArn": EVENTBRIDGE_LAMBDAINVOKE_ROLE,
            "Input": json.dumps(event)  # forward same exact event to revoke lambda
        }
    )

    return {
        "statusCode": 200,
        "body": json.dumps({
            "status": "ASSIGNMENT_CREATED",
            "revoke_scheduled_at": run_time
        })
    }


# import json
# import boto3
# import os

# sso_admin = boto3.client('sso-admin')

# def lambda_handler(event, context):
#     # Required inputs passed in event
#     instance_arn      = event['instance_arn']
#     account_id        = event['account_id']
#     permission_set_arn= event['permission_set_arn']
#     principal_type    = event.get('principal_type', 'USER')  # USER or GROUP
#     principal_id      = event['principal_id']

#     # Call the API
#     resp = sso_admin.create_account_assignment(
#         InstanceArn      = instance_arn,
#         TargetId         = account_id,
#         TargetType       = 'AWS_ACCOUNT',
#         PermissionSetArn = permission_set_arn,
#         PrincipalType    = principal_type,
#         PrincipalId      = principal_id
#     )

#     return {
#         'statusCode': 200,
#         'body': json.dumps({
#             'requestId' : resp['AccountAssignmentCreationStatus']['RequestId'],
#             'status'    : resp['AccountAssignmentCreationStatus']['Status'],
#             'details'   : resp['AccountAssignmentCreationStatus']
#         })
#     }
