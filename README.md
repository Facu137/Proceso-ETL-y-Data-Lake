# Proceso ETL y Data Lake

Este proyecto implementa un flujo ETL para datos de transporte, utilizando Python y SQLite.

## Instalación

1. Clona el repositorio y accede a la carpeta del proyecto.
2. Instala las dependencias ejecutando:

```sh
pip install -r requirements.txt
```

## Ejecución del flujo ETL

1. **Bronze:** Ingresa los datos desde el archivo CSV a la base de datos SQLite.
   ```sh
   python src/01_bronze.py
   ```
2. **Silver:** Limpia y transforma los datos.
   ```sh
   python src/02_silver.py
   ```
3. **Gold:** Realiza agregaciones analíticas.
   ```sh
   python src/03_gold.py
   ```
4. **Análisis:** Genera visualizaciones y responde preguntas de negocio.
   ```sh
   python src/04_analysis.py
   ```

## Notas

- El archivo CSV debe estar en `data/01_bronze/viajes_transporte.csv`.
- Los resultados y gráficos se guardan en las carpetas correspondientes dentro del directorio `output/`.