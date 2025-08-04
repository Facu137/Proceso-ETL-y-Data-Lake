# src/03_gold.py

import pandas as pd
import sqlite3
import os

# --- Configuración de Rutas ---
# La ruta base es el directorio donde se encuentra el script (src).
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# La ruta del proyecto es un nivel arriba de la carpeta 'src'
PROJECT_DIR = os.path.dirname(BASE_DIR)

# --- Rutas de la capa Silver (Entrada) ---
SILVER_DB_PATH = os.path.join(PROJECT_DIR, 'data', '02_silver', 'transporte_silver.db')
SILVER_TABLE_NAME = 'viajes_silver'

# --- Rutas de la capa Gold (Salida) ---
GOLD_DB_PATH = os.path.join(PROJECT_DIR, 'data', '03_gold', 'transporte_gold.db')
GOLD_TABLE_NAME = 'reporte_agregado_por_linea_ramal'

def aggregate_to_gold():
    """
    Lee datos de la capa Silver, los agrega y los guarda en la capa Gold.
    """
    print("--- Iniciando la etapa Gold: Agregación de Datos Analíticos ---")

    # 1. Conectar y leer datos de la capa Silver
    try:
        silver_conn = sqlite3.connect(SILVER_DB_PATH)
        print(f"Leyendo datos desde la tabla '{SILVER_TABLE_NAME}' en '{SILVER_DB_PATH}'...")
        df_silver = pd.read_sql_query(f"SELECT * FROM {SILVER_TABLE_NAME}", silver_conn)
        silver_conn.close()
        print(f"Se leyeron {len(df_silver)} filas de la capa Silver.")
    except sqlite3.OperationalError as e:
        print(f"Error al leer de la base de datos Silver: {e}")
        print("Asegúrate de haber ejecutado el script de la capa Silver primero.")
        return
    except Exception as e:
        print(f"Ocurrió un error inesperado: {e}")
        return

    # --- Aplicar Agregaciones ---
    print("\nGenerando agregaciones...")

    # 2. Agrupar por línea y ramal, y calcular las métricas solicitadas
    df_gold = df_silver.groupby(['linea', 'ramal']).agg(
        cantidad_viajes=('id_viaje', 'count'),
        total_pasajeros=('pasajeros', 'sum'),
        total_recaudacion=('recaudacion', 'sum')
    ).reset_index()
    print("  - Agregados calculados: cantidad_viajes, total_pasajeros, total_recaudacion.")

    # 3. Calcular los promedios
    df_gold['promedio_pasajeros_por_viaje'] = df_gold['total_pasajeros'] / df_gold['cantidad_viajes']
    df_gold['promedio_recaudacion_por_viaje'] = df_gold['total_recaudacion'] / df_gold['cantidad_viajes']
    print("  - Métricas de promedio calculadas.")

    print("\nAgregaciones completadas. Primeras 5 filas de la capa Gold:")
    print(df_gold.head())

    # 4. Guardar los datos agregados en la capa Gold
    os.makedirs(os.path.dirname(GOLD_DB_PATH), exist_ok=True)
    gold_conn = sqlite3.connect(GOLD_DB_PATH)
    print(f"\nGuardando datos agregados en la tabla '{GOLD_TABLE_NAME}' en '{GOLD_DB_PATH}'...")
    df_gold.to_sql(GOLD_TABLE_NAME, gold_conn, if_exists='replace', index=False)
    gold_conn.close()
    print("Datos guardados exitosamente en la capa Gold.")

    print("\n--- Proceso de la capa Gold finalizado. ---")

if __name__ == "__main__":
    aggregate_to_gold()