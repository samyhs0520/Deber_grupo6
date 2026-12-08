import os
import io
import pandas as pd

def cargar_datos_academicos() -> pd.DataFrame:
    """
    Carga el dataset rendimiento_academico.csv desde Amazon S3 si está configurada
    la variable de entorno S3_BUCKET_NAME; de lo contrario, utiliza la ruta local
    relativa en data/ para ejecución reproducible sin conexión.
    """
    bucket_name = os.getenv("S3_BUCKET_NAME", "").strip()
    s3_key = os.getenv("S3_OBJECT_KEY", "data/rendimiento_academico.csv")
    region = os.getenv("AWS_REGION", "us-east-1")

    if bucket_name:
        import boto3
        session = boto3.Session(region_name=region)
        s3_client = session.client("s3")
        response = s3_client.get_object(Bucket=bucket_name, Key=s3_key)
        contenido = response["Body"].read()
        return pd.read_csv(io.BytesIO(contenido))

    ruta_local = os.path.join(os.path.dirname(__file__), "..", "data", "rendimiento_academico.csv")
    return pd.read_csv(os.path.abspath(ruta_local))
