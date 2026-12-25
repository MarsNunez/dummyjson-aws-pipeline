import json
import pandas as pd
import boto3
from io import BytesIO

BUCKET_NAME = 'dummyjson-aws-pipeline'

s3 = boto3.client('s3')

def read_raw(ingestion_date):
    response = s3.get_object(Bucket=BUCKET_NAME, 
                             Key=f'raw/products/ingestion_date={ingestion_date}/products.json')

    content = response['Body'].read()
    data = json.loads(content)
    return data

def transform_products(df):
    df = df.drop(columns=['reviews', 'images', 'meta_qrCode']) # Eliminamos columnas que no nos aportan nada para el analisis
    df = df.rename(columns={'discountPercentage': 'discount_percentage', # Renombramos los campos para que no nos de problemas con SQL y Athena
                            'warrantyInformation': 'warranty_information',
                            'shippingInformation': 'shipping_information',
                            'availabilityStatus': 'availability_status',
                            'returnPolicy': 'return_policy',
                            'minimumOrderQuantity': 'minimum_order_quantity',
                            'meta_updatedAt': 'meta_updated_at',
                            'meta_createdAt': 'meta_created_at'})
    df['meta_created_at'] = pd.to_datetime(df['meta_created_at'], utc=True) # Cambiamos el formato a UTC para normalizar su upload
    df['meta_updated_at'] = pd.to_datetime(df['meta_updated_at'], utc=True)
    return df

def write_processed(df, ingestion_date):
    buffer = BytesIO()
    df.to_parquet(buffer, index=False)
    data = buffer.getvalue()
    key=f'processed/products/ingestion_date={ingestion_date}/products.parquet'

    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=key,
        Body=data,
        ContentType="application/octet-stream"
    )

    return key

if __name__ == '__main__':
    ingestion_date='2026-12-18'
    data = read_raw(ingestion_date)
    df = pd.json_normalize(data['products'], sep='_') # Aplanamos el ds porque una tabla necesita datos simples, usadas en SQL, Parket, Athena.
    df = transform_products(df)
    key = write_processed(df, ingestion_date)
    print(f"{len(df)} productos procesados en s3://{BUCKET_NAME}/{key}")

    