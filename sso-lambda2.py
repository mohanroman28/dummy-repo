import boto3, json

sso_admin = boto3.client("sso-admin")
sns       = boto3.client("sns")

# set your SNS topic ARN here (or pass via env var)
SNS_TOPIC_ARN = "arn:aws:sns:ap-south-1:111111111111:permission-expire-topic"

def lambda_handler(event, context):

    instance_arn       = event["instance_arn"]
    account_id         = event["account_id"]
    permission_set_arn = event["permission_set_arn"]
    principal_type     = event["principal_type"]      # USER or GROUP
    principal_id       = event["principal_id"]

    response = sso_admin.delete_account_assignment(
        InstanceArn = instance_arn,
        PermissionSetArn = permission_set_arn,
        PrincipalType = principal_type,
        PrincipalId = principal_id,
        TargetId = account_id,
        TargetType = "AWS_ACCOUNT"
    )

    # publish SNS message
    msg = f"Permission revoked successfully for principal {principal_id} on account {account_id} (permission set: {permission_set_arn})"
    sns.publish(
        TopicArn=SNS_TOPIC_ARN,
        Message=msg,
        Subject="AWS Identity Center Access Auto-Revoke"
    )

    return {
        "statusCode": 200,
        "body": json.dumps({
            "status": "REVOKED_SUCCESSFULLY",
            "message": "User/Group permission removed after timed schedule + SNS sent"
        })
    }




# import boto3, json

# sso_admin = boto3.client("sso-admin")

# def lambda_handler(event, context):

#     instance_arn       = event["instance_arn"]
#     account_id         = event["account_id"]
#     permission_set_arn = event["permission_set_arn"]
#     principal_type     = event["principal_type"]      # USER or GROUP
#     principal_id       = event["principal_id"]

#     response = sso_admin.delete_account_assignment(
#         InstanceArn = instance_arn,
#         PermissionSetArn = permission_set_arn,
#         PrincipalType = principal_type,
#         PrincipalId = principal_id,
#         TargetId = account_id,
#         TargetType = "AWS_ACCOUNT"
#     )

#     return {
#         "statusCode": 200,
#         "body": json.dumps({
#             "status": "REVOKED_SUCCESSFULLY",
#             "message": "User/Group permission removed after timed schedule"
#         })
#     }
