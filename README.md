# Proyecto: Análisis de abandono de clientes (Customer Churn)

## Pregunta
¿Qué características de los clientes están más relacionadas con el abandono del servicio y qué segmentos deberían priorizarse en una estrategia de retención?

## Fuente
IBM Telco Customer Churn: https://github.com/IBM/telco-customer-churn-on-icp4d  
CSV directo: https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv

Dataset público de una empresa ficticia de telecomunicaciones. No son datos de Integratel ni de clientes reales.

## Requisitos
Python 3.10 o superior.

## Ejecución en Windows (PowerShell)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/analisis.py
```
El script descarga el CSV, valida su SHA-256, limpia los datos, calcula métricas, genera tres gráficos, `outputs/results.json` y `Informe_Final_Churn_Telco.pdf`.

## Estructura
- `src/analisis.py`: descarga, limpieza, análisis, gráficos y generación del informe.
- `data/raw/`: archivo original descargado.
- `data/processed/`: dataset limpio.
- `outputs/figures/`: tres visualizaciones.
- `outputs/results.json`: métricas calculadas por Python.
- `index.html`: página pública que presenta los resultados.

## Publicar en GitHub y GitHub Pages
1. Crear un repositorio público en GitHub.
2. Subir todos los archivos del proyecto (no subir `.venv`).
3. Ejecutar el script y comprobar que existan `outputs/results.json` y los tres PNG.
4. En GitHub: Settings > Pages > Deploy from a branch > `main` > `/ (root)` > Save.
5. Esperar el despliegue y abrir la URL que GitHub Pages muestre.
6. Verificar en una ventana privada que la página y las imágenes carguen.
7. Entregar el enlace del repositorio y el enlace público de la página.

## Validación
El código informa registros antes y después, convierte `TotalCharges` a numérico, trata los 11 valores vacíos asociados a antigüedad cero como 0, elimina duplicados y verifica etiquetas del campo objetivo. No se inventan registros ni resultados.
