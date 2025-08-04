# src/bronze.py

import pandas as pd
import sqlite3
import os

# --- Configuración de Rutas ---
# Usamos os.path.join para que funcione en cualquier sistema operativo.
# La ruta base es el directorio donde se encuentra el script.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# La ruta del proyecto es un nivel arriba de la carpeta 'scripts'
PROJECT_DIR = os.path.dirname(BASE_DIR)

# Rutas de entrada y salida
CSV_PATH = os.path.join(PROJECT_DIR, 'data', '01_bronze', 'viajes_transporte.csv')
DB_PATH = os.path.join(PROJECT_DIR, 'data', '01_bronze', 'transporte.db')
TABLE_NAME = 'viajes'

def ingest_data_to_bronze():
    """
    Lee datos de un archivo CSV y los carga en una tabla de una base de datos SQLite
    en la capa Bronze.
    """
    print(f"Iniciando la ingesta de datos desde {CSV_PATH}...")

    # 1. Leer el archivo CSV
    try:
        # Añadimos el parámetro encoding='latin-1' para leer caracteres especiales.
        df = pd.read_csv(CSV_PATH, encoding='latin-1')
        print(f"Se leyeron {len(df)} filas del archivo CSV.")
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo en la ruta {CSV_PATH}")
        return

    # 2. Conectar a la base de datos SQLite (se creará si no existe)
    conn = sqlite3.connect(DB_PATH)
    print(f"Conexión establecida con la base de datos en {DB_PATH}.")

    # 3. Cargar el DataFrame en la tabla SQLite
    # if_exists='replace' borrará la tabla si ya existe y la creará de nuevo.
    # Esto es útil para asegurar que la ingesta sea idempotente (siempre produce
    # el mismo resultado al ejecutarla).
    df.to_sql(TABLE_NAME, conn, if_exists='replace', index=False)
    print(f"Datos cargados exitosamente en la tabla '{TABLE_NAME}'.")

    # 4. Cerrar la conexión
    conn.close()
    print("Proceso de ingesta a la capa Bronze finalizado.")

if __name__ == "__main__":
    ingest_data_to_bronze()
