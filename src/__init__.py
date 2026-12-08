import os
import io
import pandas as pd
from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="API Analítica Académica - Cloud Computing",
    description="Servicio contenerizado para consultar rendimiento académico desde S3 o almacenamiento local.",
    version="1.0.0"
)


def cargar_datos_academicos(nombre_archivo: str = "rendimiento_academico.csv") -> pd.DataFrame:
    """
    Lee el dataset CSV usando pandas desde Amazon S3 (si S3_BUCKET_NAME está definido)
    o desde la ruta relativa local data/.
    """
    bucket_name = os.getenv("S3_BUCKET_NAME", "").strip()
    region = os.getenv("AWS_REGION", "us-east-1")
    s3_key = os.getenv("S3_OBJECT_KEY", f"data/{nombre_archivo}")

    if bucket_name:
        import boto3
        session = boto3.Session(region_name=region)
        s3_client = session.client("s3")
        response = s3_client.get_object(Bucket=bucket_name, Key=s3_key)
        contenido = response["Body"].read()
        return pd.read_csv(io.BytesIO(contenido))

    base_dir = os.path.dirname(os.path.abspath(__file__))
    ruta_csv = os.path.abspath(os.path.join(base_dir, "..", "data", nombre_archivo))

    if not os.path.exists(ruta_csv):
        raise FileNotFoundError(f"No se encontró el archivo de datos en: {ruta_csv}")

    return pd.read_csv(ruta_csv)


@app.get("/")
def health_check():
    """
    Endpoint 1: Verifica que el proyecto está en ejecución y muestra
    el origen de datos configurado y el total de registros disponibles.
    """
    try:
        df = cargar_datos_academicos()
        origen = f"s3://{os.getenv('S3_BUCKET_NAME')}" if os.getenv("S3_BUCKET_NAME") else "local (data/rendimiento_academico.csv)"
        return {
            "estado": "activo",
            "mensaje": "El proyecto de analítica académica se está ejecutando correctamente.",
            "origen_datos": origen,
            "total_registros": int(len(df)),
            "asignaturas_disponibles": df[["id_asignatura", "asignatura"]].drop_duplicates().to_dict(orient="records")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al leer el dataset: {str(e)}")


@app.get("/asignaturas/{id_asignatura}")
def buscar_por_asignatura(id_asignatura: str):
    """
    Endpoint 2: Busca registros y calcula métricas resumidas filtrando por id_asignatura
    (ejemplo: ASG-101, ASG-102).
    """
    try:
        df = cargar_datos_academicos()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al cargar el CSV: {str(e)}")

    filtro = df[df["id_asignatura"].str.upper() == id_asignatura.strip().upper()]

    if filtro.empty:
        raise HTTPException(
            status_code=404,
            detail=f"No se encontraron registros para el id_asignatura '{id_asignatura}'."
        )

    nombre_asignatura = filtro["asignatura"].iloc[0]
    promedio_general = round(float(filtro["promedio_general"].mean()), 2)
    total_inscritas = int(filtro["asignaturas_inscritas"].sum())
    total_aprobadas = int(filtro["asignaturas_aprobadas"].sum())
    tasa_aprobacion = round((total_aprobadas / total_inscritas) * 100, 2) if total_inscritas > 0 else 0.0

    return {
        "id_asignatura": id_asignatura.strip().upper(),
        "asignatura": nombre_asignatura,
        "total_registros": int(len(filtro)),
        "promedio_general": promedio_general,
        "tasa_aprobacion_pct": tasa_aprobacion,
        "registros": filtro.to_dict(orient="records")
    }


__all__ = ["app", "cargar_datos_academicos"]
