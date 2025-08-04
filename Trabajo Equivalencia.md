**Instituto Tecnológico de Santiago del Estero**  
**Tecnicatura Superior en Ciencia de Datos e Inteligencia Artificial**  
**BASE DE DATOS - 2025**

> ITSE

# Trabajo de Aplicación
## Simulación de Proceso ETL y Data Lake Abierto

### Objetivo general:
Desarrollar un proceso ETL (Extract, Transform, Load) que permita construir una base para análisis sobre transporte urbano, empleando herramientas de software libre o de bajo requerimiento técnico.

### Herramientas sugeridas (seleccionar al menos una por etapa):
*   **ETAPA EXTRACT:**
    *   `LibreOffice Calc` / `OpenOffice Calc`
    *   Python + pandas (`read_csv`)
    *   `DB Browser for SQLite`
*   **ETAPA TRANSFORM:**
    *   SQL (en `MySQL`, `SQLite`, `PostgreSQL`)
    *   Python + pandas
    *   `OpenRefine`
*   **ETAPA LOAD y ANÁLISIS:**
    *   SQL (consultas agregadas)
    *   Python (agrupamientos con pandas)

### Descripción de la actividad:
#### Fuente de datos:
Puede seleccionar un dataset de su interés y adaptar las consignas según el problema detectado, o bien utilizar el archivo `viajes_transporte.csv` proporcionado por la cátedra. Sea cual sea el origen de datos, este deberá ser procesado mediante las etapas de un Data Lake simulado: **Bronze, Silver y Gold**, adaptando la arquitectura lógica a la herramienta seleccionada.

### ETAPAS DEL PROCESO

#### 1. Capa Bronze - Datos crudos
Importe o cargue los datos tal como vienen en el archivo CSV en una tabla. No realizar transformaciones en esta etapa.  
**Objetivo:** disponer de una copia original que refleje errores, valores faltantes, y formatos dispares.

#### 2. Capa Silver – Limpieza y transformación
Aplique las siguientes transformaciones, en caso de utilizar `viajes_transporte.csv`:
*   Reemplazar valores nulos en `ramal` por **"Desconocido"**
*   Reemplazar valores nulos en `pasajeros` y `recaudación` por **0**
*   Crear un nuevo campo `trayecto` como concatenación de `origen` y `destino`
*   Convertir `línea` a **mayúsculas**

Estas transformaciones se pueden hacer usando funciones en `OpenRefine`, o sentencias SQL/Python según la herramienta elegida.  
En el caso de utilizar otro dataset, indique las transformaciones a realizar.

#### 3. Capa Gold - Datos analíticos
Agrupe la información por `línea` y `ramal`, generando:
*   cantidad total de viajes
*   total de pasajeros
*   total de recaudación
*   promedio de pasajeros por viaje
*   promedio de recaudación por viaje

### Consultas y Análisis
Elabore visualizaciones o tablas para responder las siguientes preguntas:
1.  ¿Cuál es la **línea** que más pasajeros transportó en total?
2.  ¿Qué **línea** tiene mayor recaudación promedio por viaje?
3.  ¿Qué **trayectos** (origen - destino) son los más recorridos?
4.  ¿Cuál es el **día** con más cantidad de viajes realizados?
5.  ¿Qué **porcentaje** de viajes tuvo recaudación igual a cero?

### Reflexión Final (incluir en el informe PDF)
*   ¿Qué errores o inconsistencias detectaste en los datos crudos?
*   ¿Qué importancia tienen las transformaciones en la calidad del análisis?
*   ¿Qué decisiones podrías tomar como analista con los resultados obtenidos?

*En el caso de utilizar otro dataset, indique las agrupaciones realizadas, las consultas, análisis realizados y las reflexiones finales.*

### Entregables
*   **Informe en PDF** con:
    *   Breve descripción de las herramientas seleccionadas
    *   Capturas del proceso (pantallas o código)
    *   Consultas respondidas con resultados y/o visualizaciones
    *   Reflexión final
*   **Archivo complementario:**
    *   Si uso SQL, entregue un archivo `.sql` con la creación y carga de tablas.
    *   Si uso código Python, entregue el `.ipynb` o `.py`.

### Defensa
En el examen de equivalencia deberá exponer el trabajo:
*   El recorrido por las tres capas del Data Lake
*   Cómo seleccionó y utilizó las herramientas
*   Los principales hallazgos y recomendaciones