import boto3
import requests
from datetime import datetime, timezone

s3 = boto3.client('s3')  # Client es el objeto con el que Python habla con "X" servicio de AWS, con glue sería: boto3.client("glue")

# print(s3.list_buckets())

BUCKET_NAME = "dummyjson-aws-pipeline"

def extract_products():
    data = requests.get('https://dummyjson.com/products?limit=0').json()
    return data

def validate(data):
    if len(data['products']) != data['total']: print('error')

def upload_to_s3(data):
    hoy_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=f'raw/products/ingestion_date={hoy_utc}/products.json',
        Body=data['products'],
        ContentType="application/json"
    )

    print(f'{data['products']} productos subidos a raw/products/ingestion_date={hoy_utc}/products.json')

# buckets_data = s3.list_buckets()

# for bucket in buckets_data['Buckets']:
#     print(f'Bucket: {bucket['Name']} | Creado: {bucket['CreationDate']}')

print(extract_products())
validate(extract_products())
upload_to_s3(extract_products())






