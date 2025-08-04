# src/02_silver.py

import pandas as pd
import sqlite3
import os
from datetime import datetime

# --- Configuración de Rutas ---
# La ruta base es el directorio donde se encuentra el script (src).
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# La ruta del proyecto es un nivel arriba de la carpeta 'src'
PROJECT_DIR = os.path.dirname(BASE_DIR)

# --- Rutas de la capa Bronze (Entrada) ---
BRONZE_DB_PATH = os.path.join(PROJECT_DIR, 'data', '01_bronze', 'transporte.db')
BRONZE_TABLE_NAME = 'viajes'

# --- Rutas de la capa Silver (Salida) ---
SILVER_DB_PATH = os.path.join(PROJECT_DIR, 'data', '02_silver', 'transporte_silver.db')
SILVER_TABLE_NAME = 'viajes_silver'
LOG_PATH = os.path.join(PROJECT_DIR, 'data', '02_silver', 'silver_log.md')

def transform_to_silver():
    """
    Lee datos de la capa Bronze, aplica transformaciones y los guarda en la capa Silver.
    """
    print("--- Iniciando la etapa Silver: Limpieza y Transformación de Datos ---")

    # Lista para guardar los mensajes de log
    log_messages = []

    # 1. Conectar y leer datos de la capa Bronze
    try:
        bronze_conn = sqlite3.connect(BRONZE_DB_PATH)
        print(f"Leyendo datos desde la tabla '{BRONZE_TABLE_NAME}' en '{BRONZE_DB_PATH}'...")
        df = pd.read_sql_query(f"SELECT * FROM {BRONZE_TABLE_NAME}", bronze_conn)
        bronze_conn.close()
        print(f"Se leyeron {len(df)} filas de la capa Bronze.")
    except sqlite3.OperationalError as e:
        print(f"Error al leer de la base de datos Bronze: {e}")
        print("Asegúrate de haber ejecutado el script de la capa Bronze primero.")
        return
    except Exception as e:
        print(f"Ocurrió un error inesperado: {e}")
        return

    # --- Aplicar Transformaciones ---
    print("\nAplicando transformaciones...")

    # Copiamos el dataframe para mantener el original intacto (buena práctica)
    df_silver = df.copy()

    # --- Limpieza de Nombres de Columnas ---
    # (Buena práctica) Limpiar los nombres de las columnas para evitar errores.
    # Este debe ser el PRIMER paso de la transformación.
    df_silver.columns = df_silver.columns.str.strip().str.lower()
    print(f"\nColumnas limpiadas y en minúsculas: {df_silver.columns.tolist()}")

    # --- Transformaciones y Limpieza de Datos ---

    # 2. Estandarizar texto a Title Case para Origen, Destino y Ramal
    df_silver['origen'] = df_silver['origen'].str.title()
    df_silver['destino'] = df_silver['destino'].str.title()
    df_silver['ramal'] = df_silver['ramal'].fillna('Desconocido').str.title()
    print("  - Columnas de texto estandarizadas a Title Case.")

    # 3. Limpiar y convertir la columna 'linea' a tipo numérico
    # Guardamos las filas problemáticas ANTES de la conversión
    lineas_invalidas = df_silver[pd.to_numeric(df_silver['linea'], errors='coerce').isna() & df_silver['linea'].notna()]
    if not lineas_invalidas.empty:
        log_messages.append("## Líneas con valores no numéricos\n")
        log_messages.append(f"Se encontraron {len(lineas_invalidas)} filas donde la columna 'linea' no es un número válido. Se han establecido como `<NA>`.\n")
        log_messages.append(lineas_invalidas.to_markdown(index=False))
    df_silver['linea'] = pd.to_numeric(df_silver['linea'], errors='coerce').astype('Int64')
    print("  - Columna 'linea' convertida a tipo numérico (Int64).")

    # 4. Combinar y limpiar 'fecha' y 'hora' en una sola columna 'fecha_hora'
    # Rellenamos NaNs con strings vacíos para poder concatenar sin errores
    fecha_str = df_silver['fecha'].fillna('').astype(str)
    hora_str = df_silver['hora'].fillna('').astype(str)
    
    # Limpiamos formatos de hora comunes y combinamos
    datetime_str = (fecha_str + ' ' + hora_str.str.replace('hs', ':00', regex=False).str.replace('.', ':', regex=False)).str.strip()
    
    # Convertimos a datetime, los formatos inválidos se volverán NaT
    df_silver['fecha_hora'] = pd.to_datetime(datetime_str, errors='coerce', dayfirst=True, format='mixed')
    
    # Identificar y registrar filas con fechas inválidas
    fechas_invalidas = df_silver[df_silver['fecha_hora'].isna() & (datetime_str != '')]
    if not fechas_invalidas.empty:
        log_messages.append("\n## Fechas y Horas Inválidas\n")
        log_messages.append(f"Se encontraron {len(fechas_invalidas)} filas que no pudieron ser convertidas a un formato de fecha y hora válido. Se han establecido como `<NA>`.\n")
        log_messages.append(fechas_invalidas[['fecha', 'hora']].to_markdown(index=False))
    
    # Eliminar las columnas originales
    df_silver = df_silver.drop(columns=['fecha', 'hora'])
    print("  - Columnas 'fecha' y 'hora' combinadas y convertidas a 'fecha_hora' (datetime).")

    # 5. Limpiar y convertir 'pasajeros' y 'recaudacion'
    df_silver['pasajeros'] = pd.to_numeric(df_silver['pasajeros'], errors='coerce').fillna(0).astype(int)
    df_silver['recaudacion'] = pd.to_numeric(df_silver['recaudacion'], errors='coerce').fillna(0).astype(float)
    print("  - Columnas 'pasajeros' y 'recaudacion' limpiadas y convertidas a int/float.")

    # 6. Crear un nuevo campo `trayecto` como concatenación de `origen` y `destino`
    df_silver['trayecto'] = df_silver['origen'] + ' - ' + df_silver['destino']
    print("  - Creada la columna 'trayecto'.")

    # --- Finalización ---
    print("\nTransformaciones completadas. Tipos de datos resultantes:")
    print(df_silver.info())
    print("\nPrimeras 5 filas de la capa Silver:")
    print(df_silver.head())

    # 7. Guardar los datos transformados en la capa Silver
    os.makedirs(os.path.dirname(SILVER_DB_PATH), exist_ok=True)
    silver_conn = sqlite3.connect(SILVER_DB_PATH)
    print(f"\nGuardando datos transformados en la tabla '{SILVER_TABLE_NAME}' en '{SILVER_DB_PATH}'...")
    df_silver.to_sql(SILVER_TABLE_NAME, silver_conn, if_exists='replace', index=False)
    silver_conn.close()
    print("Datos guardados exitosamente en la capa Silver.")

    # 8. Escribir el archivo de log
    with open(LOG_PATH, 'w', encoding='utf-8') as f:
        f.write(f"# Log del Proceso Silver - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        if not log_messages:
            f.write("No se encontraron problemas de calidad de datos en esta ejecución.\n")
        else:
            f.write("\n\n".join(log_messages))
    print(f"Log de calidad de datos guardado en '{LOG_PATH}'.")

    print("\n--- Proceso de la capa Silver finalizado. ---")

if __name__ == "__main__":
    transform_to_silver()
