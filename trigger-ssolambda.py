import boto3
import json

lambda_client = boto3.client("lambda", region_name="us-east-1")

payload = {
    "instance_arn":      "arn:aws:sso:::instance/ssoins-123456abcd",
    "account_id":        "123456789012",
    "permission_set_arn":"arn:aws:sso:::permissionSet/ssoins-123456abcd/ps-abcde12345",
    "principal_type":    "USER",
    "principal_id":      "d-1234abcd-5678-efgh-ijkl-mnopqr6789"
}

response = lambda_client.invoke(
    FunctionName="LambdaNameWhereCreateAssignmentIsConfigured",## lambda name
    InvocationType='RequestResponse',
    Payload=json.dumps(payload)
)

print(response['Payload'].read().decode("utf-8"))
