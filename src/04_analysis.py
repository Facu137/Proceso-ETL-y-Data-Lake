# src/04_analysis.py

import pandas as pd
import sqlite3
import os
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# --- Configuración de Estilo para Gráficos ---
sns.set_theme(style="whitegrid")
plt.style.use('seaborn-v0_8-talk')

# --- Configuración de Rutas ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)

# Rutas de las capas de datos
SILVER_DB_PATH = os.path.join(PROJECT_DIR, 'data', '02_silver', 'transporte_silver.db')
GOLD_DB_PATH = os.path.join(PROJECT_DIR, 'data', '03_gold', 'transporte_gold.db')

# Ruta para guardar las imágenes del informe
IMG_DIR = os.path.join(PROJECT_DIR, 'docs', 'img')
os.makedirs(IMG_DIR, exist_ok=True)

def run_analysis():
    """
    Realiza el análisis final a partir de las capas Silver y Gold,
    y genera las visualizaciones para el informe.
    """
    print("--- Iniciando la etapa de Análisis y Visualización ---")

    # --- Carga de Datos ---
    try:
        # Conectar a las bases de datos
        silver_conn = sqlite3.connect(SILVER_DB_PATH)
        gold_conn = sqlite3.connect(GOLD_DB_PATH)

        # Leer datos. Gold para agregados, Silver para detalles.
        df_silver = pd.read_sql("SELECT * FROM viajes_silver", silver_conn, parse_dates=['fecha_hora'])
        df_gold = pd.read_sql("SELECT * FROM reporte_agregado_por_linea_ramal", gold_conn)

        silver_conn.close()
        gold_conn.close()
        print("Datos cargados desde las capas Silver y Gold.")
    except Exception as e:
        print(f"Error al cargar los datos: {e}")
        print("Asegúrate de haber ejecutado los scripts de las capas Bronze, Silver y Gold.")
        return

    # --- Respondiendo a las Preguntas de Negocio ---

    # 1. ¿Cuál es la línea que más pasajeros transportó en total?
    total_pasajeros_linea = df_silver.groupby('linea')['pasajeros'].sum().sort_values(ascending=False)
    linea_mas_pasajeros = total_pasajeros_linea.index[0]
    print(f"\n1. Línea con más pasajeros: Línea {int(linea_mas_pasajeros)} ({int(total_pasajeros_linea.iloc[0])} pasajeros)")
    
    plt.figure(figsize=(12, 7))
    sns.barplot(x=total_pasajeros_linea.index, y=total_pasajeros_linea.values, hue=total_pasajeros_linea.index, palette="viridis", order=total_pasajeros_linea.index, legend=False)
    plt.title('Total de Pasajeros por Línea')
    plt.xlabel('Línea')
    plt.ylabel('Total de Pasajeros')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, '01_pasajeros_por_linea.png'))
    print("   > Gráfico '01_pasajeros_por_linea.png' guardado.")

    # 2. ¿Qué línea tiene mayor recaudación promedio por viaje?
    recaudacion_promedio_linea = df_gold.groupby('linea')['promedio_recaudacion_por_viaje'].mean().sort_values(ascending=False)
    linea_mayor_recaudacion = recaudacion_promedio_linea.index[0]
    print(f"\n2. Línea con mayor recaudación promedio por viaje: Línea {int(linea_mayor_recaudacion)} (${recaudacion_promedio_linea.iloc[0]:.2f} por viaje)")

    plt.figure(figsize=(12, 7))
    sns.barplot(x=recaudacion_promedio_linea.index, y=recaudacion_promedio_linea.values, hue=recaudacion_promedio_linea.index, palette="plasma", order=recaudacion_promedio_linea.index, legend=False)
    plt.title('Recaudación Promedio por Viaje por Línea')
    plt.xlabel('Línea')
    plt.ylabel('Recaudación Promedio ($)')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, '02_recaudacion_promedio_por_linea.png'))
    print("   > Gráfico '02_recaudacion_promedio_por_linea.png' guardado.")

    # 3. ¿Qué trayectos (origen - destino) son los más recorridos?
    trayectos_mas_recorridos = df_silver['trayecto'].value_counts().head(5)
    print("\n3. Los 5 trayectos más recorridos son:")
    print(trayectos_mas_recorridos)

    plt.figure(figsize=(12, 8))
    sns.barplot(x=trayectos_mas_recorridos.values, y=trayectos_mas_recorridos.index, hue=trayectos_mas_recorridos.index, palette="magma", orient='h', legend=False)
    plt.title('Top 5 Trayectos Más Recorridos')
    plt.xlabel('Cantidad de Viajes')
    plt.ylabel('Trayecto (Origen - Destino)')
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, '03_top_trayectos.png'))
    print("   > Gráfico '03_top_trayectos.png' guardado.")

    # 4. ¿Cuál es el día con más cantidad de viajes realizados?
    df_silver['dia_semana'] = df_silver['fecha_hora'].dt.day_name()
    dias_ordenados = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    viajes_por_dia = df_silver['dia_semana'].value_counts().reindex(dias_ordenados)
    dia_mas_viajes = viajes_por_dia.idxmax()
    print(f"\n4. El día con más viajes es: {dia_mas_viajes} ({int(viajes_por_dia.max())} viajes)")

    plt.figure(figsize=(12, 7))
    sns.barplot(x=viajes_por_dia.index, y=viajes_por_dia.values, hue=viajes_por_dia.index, palette="crest", legend=False)
    plt.title('Cantidad de Viajes por Día de la Semana')
    plt.xlabel('Día de la Semana')
    plt.ylabel('Cantidad de Viajes')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, '04_viajes_por_dia.png'))
    print("   > Gráfico '04_viajes_por_dia.png' guardado.")

    # 5. ¿Qué porcentaje de viajes tuvo recaudación igual a cero?
    total_viajes = len(df_silver)
    viajes_recaudacion_cero = len(df_silver[df_silver['recaudacion'] == 0])
    porcentaje_cero = (viajes_recaudacion_cero / total_viajes) * 100 if total_viajes > 0 else 0
    print(f"\n5. Porcentaje de viajes con recaudación cero: {porcentaje_cero:.2f}%")

    plt.figure(figsize=(8, 8))
    pie_data = [viajes_recaudacion_cero, total_viajes - viajes_recaudacion_cero]
    pie_labels = ['Recaudación Cero', 'Con Recaudación']
    plt.pie(pie_data, labels=pie_labels, autopct='%1.1f%%', startangle=90, colors=sns.color_palette("pastel")[2:4])
    plt.title('Proporción de Viajes con Recaudación Cero')
    plt.savefig(os.path.join(IMG_DIR, '05_proporcion_recaudacion_cero.png'))
    print("   > Gráfico '05_proporcion_recaudacion_cero.png' guardado.")

    print("\n--- Análisis finalizado. Los gráficos se han guardado en la carpeta 'informe/img/'. ---")

if __name__ == "__main__":
    # Dependencias necesarias para este script:
    # pip install pandas matplotlib seaborn
    run_analysis()
