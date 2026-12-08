# Infraestructura Cloud Reproducible para Analítica Académica

Proyecto base de analítica académica desarrollado bajo arquitectura reproducible con **AWS (VPC, EC2, S3, IAM)**, **GitHub** y **Docker**.

## Estructura del Proyecto

```text
lab-aws-analitica-academica/
├── data/
│   └── rendimiento_academico.csv          # Dataset académico simulado (300 registros)
├── notebooks/
│   └── analisis_infraestructura_cloud.ipynb # Notebook de validación e indicadores
├── outputs/
│   ├── promedio_por_carrera.csv           # Indicador 1: Promedio general por carrera
│   └── tasa_aprobacion_por_periodo.csv    # Indicador 2: Tasa de aprobación por periodo
├── src/
│   ├── __init__.py
│   └── s3_loader.py                       # Módulo de lectura dual (Amazon S3 / local)
├── Dockerfile                             # Imagen reproducible Python 3.11-slim
├── requirements.txt                       # Dependencias fijadas
├── .gitignore                             # Exclusión de llaves privadas y credenciales
└── .dockerignore                          # Exclusión de archivos innecesarios en imagen
```

## Ejecución con Docker

1. **Construir la imagen:**
   ```bash
   docker build -t uide-analitica:lab .
   ```

2. **Ejecutar en modo local (usando `data/rendimiento_academico.csv`):**
   ```bash
   docker run --rm -it -p 127.0.0.1:8000:8000 uide-analitica:lab
   ```

3. **Ejecutar conectado a Amazon S3 (usando el Rol IAM de EC2 sin credenciales estáticas):**
   ```bash
   docker run --rm -it -p 127.0.0.1:8000:8000 \
     -e S3_BUCKET_NAME="nombre-de-tu-bucket" \
     -e S3_OBJECT_KEY="data/rendimiento_academico.csv" \
     uide-analitica:lab
   ```
