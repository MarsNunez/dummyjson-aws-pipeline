import boto3
import requests
from datetime import datetime, timezone
import json

s3 = boto3.client('s3')  # Client es el objeto con el que Python habla con "X" servicio de AWS, con glue sería: boto3.client("glue")

BUCKET_NAME = "dummyjson-aws-pipeline"

def extract_products():
    response = requests.get('https://dummyjson.com/products', params={"limit": 0}, timeout=30)
    response.raise_for_status()
    data = response.json()

    return data

def validate(data):
    if len(data['products']) != data['total']:
        raise ValueError(f"Produts not extracted correctly: expectet {data['total']} got {len(data['products'])}")

def upload_to_s3(data):
    hoy_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    key = f'raw/products/ingestion_date={hoy_utc}/products.json'

    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=key,
        Body=json.dumps(data),
        ContentType="application/json"
    )
    return key
    
if __name__ == '__main__':
    data = extract_products()
    validate(data)
    key = upload_to_s3(data)
    print(f'{len(data['products'])} productos subidos a s3://{BUCKET_NAME}/{key}')






