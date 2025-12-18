import boto3
import json

lambda_client = boto3.client('lambda', region_name='us-east-1')

payload = {
    "message": "lambda called from local",
    "source": "local-pc"
}

response = lambda_client.invoke(
    FunctionName='Lambda1-trigger-lambda2',
    InvocationType='RequestResponse',
    Payload=json.dumps(payload)
)

print(response['StatusCode'])
print(response['Payload'].read())
