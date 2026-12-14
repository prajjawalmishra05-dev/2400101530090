
import json
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def export_powerbi_json(df):
    return json.dumps(
        df.to_dict(orient="records"),
        default=str,
        indent=4
    )

def create_pdf_report(df, filename):
    pdf = canvas.Canvas(filename, pagesize=A4)

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, 800, "DashGenius AI - Data Report")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 770, f"Rows: {len(df)}")
    pdf.drawString(50, 750, f"Columns: {len(df.columns)}")
    pdf.drawString(
        50, 730,
        f"Missing values: {df.isnull().sum().sum()}"
    )

    pdf.save()
