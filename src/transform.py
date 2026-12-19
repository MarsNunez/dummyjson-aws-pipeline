import json
import pandas as pd
import boto3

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
    df = df.rename(columns={'discountPercentage': 'discount_percentage', 
                            'warrantyInformation': 'warranty_information',
                            'shippingInformation': 'shipping_information',
                            'availabilityStatus': 'availability_status',
                            'returnPolicy': 'return_policy',
                            'minimumOrderQuantity': 'minimum_order_quantity',
                            'meta_updatedAt': 'meta_updated_at',
                            'meta_createdAt': 'meta_created_at'})
    df['meta_created_at'] = pd.to_datetime(df['meta_created_at'], utc=True)
    df['meta_updated_at'] = pd.to_datetime(df['meta_updated_at'], utc=True)
    return df

if __name__ == '__main__':
    data = read_raw('2026-12-18')
    df = pd.json_normalize(data['products'], sep='_')

    df = transform_products(df)
    print(df.shape)
    print(df.dtypes)

    