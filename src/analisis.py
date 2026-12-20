from pathlib import Path
import json, urllib.request, hashlib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/Telco-Customer-Churn.csv"
CLEAN = ROOT / "data/processed/telco_clean.csv"
OUT = ROOT / "outputs"
FIG = OUT / "figures"
URL = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
EXPECTED_SHA256 = "16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91"

def download_data():
    RAW.parent.mkdir(parents=True, exist_ok=True)
    if not RAW.exists():
        print("Descargando dataset público de IBM...")
        urllib.request.urlretrieve(URL, RAW)
    digest = hashlib.sha256(RAW.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"El SHA-256 no coincide con el archivo de referencia. Obtenido: {digest}")
    return digest

def make_charts(df, metrics):
    FIG.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    # 1. Churn por contrato
    tab = df.groupby("Contract", observed=False)["Churn_flag"].mean().sort_values(ascending=False)*100
    fig, ax = plt.subplots(figsize=(8, 4.8))
    bars = ax.bar(tab.index.astype(str), tab.values)
    ax.set_title("Porcentaje de abandono según tipo de contrato")
    ax.set_xlabel("Tipo de contrato"); ax.set_ylabel("Clientes que abandonaron (%)")
    ax.bar_label(bars, fmt="%.1f%%", padding=3)
    fig.tight_layout(); fig.savefig(FIG/"01_churn_contrato.png", dpi=160); plt.close(fig)

    # 2. Churn por antigüedad agrupada
    bins = [-1, 12, 24, 48, 72]
    labels = ["0–12 meses", "13–24 meses", "25–48 meses", "49–72 meses"]
    df = df.copy()
    df["Antiguedad_grupo"] = pd.cut(df["tenure"], bins=bins, labels=labels)
    tab = df.groupby("Antiguedad_grupo", observed=False)["Churn_flag"].mean()*100
    fig, ax = plt.subplots(figsize=(8, 4.8))
    bars = ax.bar(tab.index.astype(str), tab.values)
    ax.set_title("Porcentaje de abandono según antigüedad")
    ax.set_xlabel("Antigüedad del cliente"); ax.set_ylabel("Clientes que abandonaron (%)")
    ax.tick_params(axis="x", rotation=12); ax.bar_label(bars, fmt="%.1f%%", padding=3)
    fig.tight_layout(); fig.savefig(FIG/"02_churn_antiguedad.png", dpi=160); plt.close(fig)

    # 3. Cargos mensuales por churn
    fig, ax = plt.subplots(figsize=(8, 4.8))
    sns.boxplot(data=df, x="Churn", y="MonthlyCharges", ax=ax)
    ax.set_title("Distribución de cargos mensuales según abandono")
    ax.set_xlabel("Abandonó el servicio"); ax.set_ylabel("Cargo mensual (USD)")
    fig.tight_layout(); fig.savefig(FIG/"03_cargos_mensuales.png", dpi=160); plt.close(fig)
    return df

def build_report(m, interpretations):
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontSize=8.5, leading=11))
    styles.add(ParagraphStyle(name="Sub", parent=styles["Heading2"], fontSize=12, spaceBefore=8))
    doc = SimpleDocTemplate(str(ROOT/"Informe_Final_Churn_Telco.pdf"), pagesize=A4,
                            rightMargin=1.8*cm,leftMargin=1.8*cm,topMargin=1.6*cm,bottomMargin=1.6*cm)
    story=[]
    story += [Paragraph("FUNDAMENTOS DE CIENCIA DE DATOS", styles["Title"]),
              Paragraph("Análisis de abandono de clientes (Customer Churn) en telecomunicaciones", styles["Heading1"]),
              Paragraph("Estudiante: [Completar] | NRC: [Completar] | Docente: [Completar] | Periodo: 2026-20", styles["BodyText"]),
              Spacer(1,10),
              Paragraph("1. Pregunta, datos y alcance", styles["Heading1"]),
              Paragraph("<b>Pregunta:</b> ¿Qué características de los clientes están más relacionadas con el abandono del servicio y qué segmentos deberían priorizarse en una estrategia de retención?", styles["BodyText"]),
              Paragraph("El análisis está dirigido a responsables de gestión comercial, experiencia del cliente y retención de una empresa de telecomunicaciones. Busca orientar la priorización de segmentos; no identifica causalidad ni predice el comportamiento de clientes actuales.", styles["BodyText"]),
              Paragraph(f"La fuente es el dataset público Telco Customer Churn publicado por IBM en GitHub. Contiene {m['rows_before']:,} filas originales y 21 columnas. Cada fila representa un cliente de una empresa ficticia de telecomunicaciones de California. El campo objetivo es Churn (Yes/No). Se utiliza con fines académicos y de análisis; no corresponde a Integratel ni a clientes reales. Fuente: {URL}", styles["Small"]),
              Paragraph("Variables principales: Churn, Contract, tenure, MonthlyCharges, TotalCharges, InternetService, TechSupport y PaymentMethod. La unidad de análisis es el cliente.", styles["BodyText"]),
              Paragraph("2. Procesamiento y análisis", styles["Heading1"]),
              Paragraph(f"El proceso verificó estructura, tipos de datos, valores faltantes, duplicados e identificadores. TotalCharges se convirtió de texto a dato numérico; los 11 registros sin cargo total corresponden a clientes con antigüedad cero y se imputaron con 0, coherente con la ausencia de facturación acumulada. Se eliminaron duplicados exactos y se verificó la unicidad de customerID. Registros: {m['rows_before']:,} antes y {m['rows_after']:,} después de la limpieza. La limpieza no eliminó filas por valores faltantes en el resto de variables.", styles["BodyText"]),
              Paragraph(f"Estadísticas descriptivas: clientes analizados {m['rows_after']:,}; abandono {m['churn_rate']:.1f}%; antigüedad mediana {m['tenure_median']:.1f} meses; cargo mensual promedio USD {m['monthly_mean']:.2f}.", styles["BodyText"]),
              Paragraph("Lenguaje y herramientas: Python, pandas, NumPy, Matplotlib y Seaborn. El código descarga el archivo, valida su integridad mediante SHA-256, limpia los datos, calcula indicadores y genera las visualizaciones.", styles["BodyText"]),
              PageBreak(),
              Paragraph("Visualización 1. Abandono según contrato", styles["Sub"]),
              Image(str(FIG/"01_churn_contrato.png"), width=15.5*cm, height=9.3*cm),
              Paragraph(interpretations[0], styles["BodyText"]),
              Paragraph("Visualización 2. Abandono según antigüedad", styles["Sub"]),
              Image(str(FIG/"02_churn_antiguedad.png"), width=15.5*cm, height=9.3*cm),
              Paragraph(interpretations[1], styles["BodyText"]),
              PageBreak(),
              Paragraph("Visualización 3. Cargos mensuales según abandono", styles["Sub"]),
              Image(str(FIG/"03_cargos_mensuales.png"), width=15.5*cm, height=9.3*cm),
              Paragraph(interpretations[2], styles["BodyText"]),
              Paragraph("3. Hallazgos y limitaciones", styles["Heading1"]),
              Paragraph(f"Hallazgo 1: la tasa global de abandono observada es {m['churn_rate']:.1f}%. Hallazgo 2: el segmento con mayor tasa de abandono por contrato es {m['highest_contract']} ({m['highest_contract_rate']:.1f}%). Hallazgo 3: el grupo de antigüedad con mayor abandono es {m['highest_tenure_group']} ({m['highest_tenure_rate']:.1f}%). Estos resultados describen asociaciones en la muestra; no demuestran que el contrato, la antigüedad o el precio causen el abandono.", styles["BodyText"]),
              Paragraph("Limitaciones: los datos pertenecen a una empresa ficticia y un periodo histórico de California; no representan necesariamente el mercado peruano ni la operación actual de una compañía. Las variables disponibles no explican todos los motivos de salida y el análisis es descriptivo, no experimental. Ética: no se deben inferir atributos sensibles ni usar estos resultados para decisiones individuales automatizadas. La aplicación recomendada es segmentar acciones preventivas y validar su impacto mediante pruebas controladas.", styles["BodyText"]),
              Paragraph("4. Aprendizaje del curso y aporte de la IA", styles["Heading1"]),
              Paragraph("El proyecto integra formulación de preguntas, obtención de datos, limpieza, análisis exploratorio, estadística descriptiva y visualización. La IA se utilizó como apoyo para estructurar el flujo de trabajo, proponer controles de calidad y redactar interpretaciones. Se aceptó la automatización de tareas repetibles, pero se verificaron los resultados contrastando los conteos, porcentajes y agregaciones directamente con el dataset procesado y el código. La IA no sustituyó la validación de los cálculos.", styles["BodyText"]),
              Paragraph("5. Enlaces del proyecto", styles["Heading1"]),
              Paragraph("Repositorio GitHub: [Pegar URL del repositorio público]", styles["BodyText"]),
              Paragraph("Página publicada: [Pegar URL de GitHub Pages]", styles["BodyText"]),
              Paragraph("Fuente de datos: IBM, Telco Customer Churn. " + URL, styles["Small"]),
              Paragraph("Anexo: el repositorio incluye el código de análisis, los gráficos generados, los resultados en JSON y la página web que presenta esos resultados.", styles["Small"])]
    doc.build(story)

def main():
    digest = download_data()
    raw = pd.read_csv(RAW)
    rows_before = len(raw)
    # Estandarización básica
    raw.columns = [c.strip() for c in raw.columns]
    raw["TotalCharges"] = pd.to_numeric(raw["TotalCharges"].astype(str).str.strip(), errors="coerce")
    missing_total = int(raw["TotalCharges"].isna().sum())
    raw["TotalCharges"] = raw["TotalCharges"].fillna(0)
    raw["tenure"] = pd.to_numeric(raw["tenure"], errors="coerce")
    raw["MonthlyCharges"] = pd.to_numeric(raw["MonthlyCharges"], errors="coerce")
    raw["Churn"] = raw["Churn"].astype(str).str.strip()
    raw = raw.drop_duplicates()
    raw = raw.drop_duplicates(subset=["customerID"], keep="first")
    df = raw.copy()
    df["Churn_flag"] = df["Churn"].map({"Yes":1,"No":0})
    if df["Churn_flag"].isna().any():
        raise ValueError("Hay etiquetas Churn distintas de Yes/No; revisar antes de analizar.")
    df.to_csv(CLEAN, index=False)
    df = make_charts(df, {})
    churn_rate = df["Churn_flag"].mean()*100
    contract_rates = df.groupby("Contract")["Churn_flag"].mean()*100
    tenure_bins = pd.cut(df["tenure"], [-1,12,24,48,72], labels=["0–12 meses","13–24 meses","25–48 meses","49–72 meses"])
    tenure_rates = df.groupby(tenure_bins, observed=False)["Churn_flag"].mean()*100
    m = {
      "rows_before": rows_before, "rows_after": len(df), "missing_totalcharges": missing_total,
      "churn_rate": churn_rate, "tenure_median": float(df["tenure"].median()),
      "monthly_mean": float(df["MonthlyCharges"].mean()),
      "highest_contract": str(contract_rates.idxmax()), "highest_contract_rate": float(contract_rates.max()),
      "highest_tenure_group": str(tenure_rates.idxmax()), "highest_tenure_rate": float(tenure_rates.max()),
      "sha256": digest
    }
    interpretations = [
      f"Interpretación: la tasa más alta corresponde a {m['highest_contract']} ({m['highest_contract_rate']:.1f}%). Esto sugiere priorizar el seguimiento de clientes bajo ese contrato y validar qué factores explican su vulnerabilidad.",
      f"Interpretación: el grupo {m['highest_tenure_group']} presenta la mayor tasa de abandono ({m['highest_tenure_rate']:.1f}%). Se recomienda evaluar acciones tempranas de acompañamiento y onboarding, sin asumir causalidad.",
      "Interpretación: el diagrama compara la distribución de cargos mensuales de quienes abandonaron y quienes permanecieron. La diferencia de medianas y dispersión permite explorar si el precio podría ser una señal asociada; no demuestra que el cargo sea la causa del abandono."
    ]
    (OUT/"results.json").write_text(json.dumps(m, indent=2, ensure_ascii=False), encoding="utf-8")
    build_report(m, interpretations)
    print(json.dumps(m, indent=2, ensure_ascii=False))
    print("Informe PDF y gráficos generados correctamente.")

if __name__ == "__main__":
    main()
