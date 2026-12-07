from pathlib import Path
import json
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from .engine import Inputs, calculate

BASE = Path(__file__).parent
app = FastAPI(title="Biodiesel Process & Quality Lab", version="1.0.0")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")

class Case(BaseModel):
    feedstock: str = "Waste Cooking Oil"
    oil_amount: float = Field(500, gt=0)
    oil_unit: str = "mL"
    oil_density: float = Field(910, gt=0)
    ffa_pct: Optional[float] = Field(None, ge=0, le=100)
    moisture_pct: Optional[float] = Field(None, ge=0, le=100)
    methanol_ml: float = Field(120, ge=0)
    methanol_purity: float = Field(99.5, ge=0, le=100)
    catalyst: str = "NaOH"
    catalyst_g: float = Field(5, ge=0)
    catalyst_pct: float = Field(1, ge=0)
    temperature_c: float = Field(60, ge=0)
    time_min: float = Field(60, ge=0)
    molar_ratio: float = Field(6, ge=0)
    rpm: float = Field(600, ge=0)
    conversion_pct: Optional[float] = Field(90, ge=0, le=100)
    actual_biodiesel_ml: Optional[float] = Field(None, ge=0)

class Analysis(BaseModel):
    case: Case
    measured: dict[str, Optional[float]] = {}
    standard: str = "ASTM D6751-24 (selected limits; grade 2-B S15 unless noted)"

def as_inputs(c: Case) -> Inputs:
    return Inputs(**c.model_dump())

@app.get("/", response_class=HTMLResponse)
def index():
    return FileResponse(BASE / "static" / "index.html")

@app.get("/api/standards")
def standards():
    return json.loads((BASE / "standards.json").read_text(encoding="utf-8"))

@app.post("/api/calculate")
def calculate_api(c: Case):
    try:
        return calculate(as_inputs(c))
    except ValueError as e:
        raise HTTPException(422, str(e))

@app.post("/api/analyze")
def analyze(a: Analysis):
    cfg = json.loads((BASE / "standards.json").read_text(encoding="utf-8"))
    if a.standard not in cfg:
        raise HTTPException(422, "Unknown standard")
    limits = cfg[a.standard]["limits"]
    specs = [
        ("density", "Density at 15°C", "kg/m³", "ASTM D4052 / EN ISO 12185", "Density requires a calibrated density test; feed density is not product density."),
        ("viscosity", "Kinematic viscosity at 40°C", "mm²/s", "ASTM D445 / EN ISO 3104", "Measure product viscosity at the specified temperature."),
        ("acid", "Acid value", "mg KOH/g", "ASTM D664 / EN 14104", "Reflects acidic species; determine by titration."),
        ("flash", "Flash point", "°C", "ASTM D93 / EN ISO 3679", "Can indicate residual alcohol; use a closed-cup method."),
        ("water", "Water content", "per selected standard", "ASTM D2709 / EN ISO 12937", "Methods/units differ by standard; report a compatible measurement."),
        ("sediment", "Sediment content", "% volume", "ASTM D2709", "ASTM limit is combined water and sediment, not sediment alone."),
        ("free_glycerol", "Free glycerol", "% mass", "ASTM D6584 / EN 14105", "Determine by gas chromatography."),
        ("total_glycerol", "Total glycerol", "% mass", "ASTM D6584 / EN 14105", "Determine by gas chromatography."),
        ("ester", "Ester content", "% mass", "EN 14103", "Determine FAME ester content chromatographically."),
        ("iodine", "Iodine value", "g I₂/100 g", "EN 14111", "Requires an iodine-value assay; feedstock type alone is insufficient."),
        ("cetane", "Cetane number", "number", "ASTM D613 / EN ISO 5165", "Requires engine or validated derived cetane test."),
        ("sulfur", "Sulfur content", "mg/kg", "ASTM D5453 / EN ISO 20846", "Determine by UV fluorescence or applicable method."),
        ("oxidation", "Oxidation stability", "h", "EN 15751", "Determine by Rancimat/accelerated oxidation test."),
        ("cloud", "Cloud point", "°C", "ASTM D2500", "Measure; limit is climatic/grade dependent or report-only."),
        ("pour", "Pour point", "°C", "ASTM D97 (if required)", "Not a universal limit in the selected biodiesel standards."),
    ]
    out=[]
    for key,name,unit,method,explain in specs:
        limit=limits.get(key, {})
        value=a.measured.get(key)
        has_limit=bool(limit) and (limit.get("min") is not None or limit.get("max") is not None)
        if value is None: status="Measurement required"
        elif not has_limit: status="No selected limit; report value"
        else:
            ok=(limit.get("min") is None or value>=limit["min"]) and (limit.get("max") is None or value<=limit["max"])
            status="Within reference range" if ok else "Outside reference range"
        out.append({"key":key,"name":name,"unit":limit.get("unit",unit),"method":limit.get("method",method),"min":limit.get("min"),"max":limit.get("max"),"measured":value,"status":status,"explanation":explain + (" " + limit["note"] if limit.get("note") else "")})
    return {"standard":a.standard,"edition":cfg[a.standard]["edition"],"quality":out,"result":calculate(as_inputs(a.case))}

@app.post("/api/report")
def report(a: Analysis):
    data=analyze(a)
    path=BASE.parent / "report.pdf"
    doc=SimpleDocTemplate(str(path),pagesize=A4,rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42)
    styles=getSampleStyleSheet(); story=[]
    story += [Paragraph("INTEGRATED PROCESS DEVELOPMENT, SIMULATION AND DIGITAL QUALITY ANALYSIS OF BIODIESEL PRODUCTION FROM WASTE COOKING OIL",styles["Title"]),Spacer(1,10),Paragraph("Academic calculation report · simplified engineering model",styles["Normal"]),Spacer(1,18)]
    r=data["result"]
    rows=[["Production calculation","Value"],["Oil feed",f"{r['oil_mass_kg']:.4f} kg"],["Methanol feed",f"{r['methanol_mass_kg']:.4f} kg"],["Limiting reactant",r["limiting_reactant"]],["Theoretical FAME ceiling",f"{r['theoretical_biodiesel_kg']:.4f} kg"],["Estimated FAME (if conversion entered)",f"{r['estimated_biodiesel_kg']:.4f} kg" if r["estimated_biodiesel_kg"] is not None else "Not estimated: conversion not supplied"],["Estimated glycerol",f"{r['estimated_glycerol_kg']:.4f} kg" if r["estimated_glycerol_kg"] is not None else "Not estimated"],["Reaction-basis closure",f"{r['mass_balance_closure_pct']:.3f}%" if r["mass_balance_closure_pct"] is not None else "Not estimated"]]
    story += [Paragraph("Material balance",styles["Heading2"]),Table(rows,repeatRows=1,style=TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#17324a")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.3,colors.grey),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#edf3f7")]),("PADDING",(0,0),(-1,-1),6)])),Spacer(1,14),Paragraph("Quality analysis · user-measured values only",styles["Heading2"]),Paragraph(f"Selected reference: {data['standard']} — {data['edition']}",styles["Normal"]),Spacer(1,6)]
    qrows=[["Parameter","Measured","Reference","Method","Status"]]
    for q in data["quality"]:
        ref=(f"≥ {q['min']}" if q['min'] is not None else "") + ("; " if q['min'] is not None and q['max'] is not None else "") + (f"≤ {q['max']}" if q['max'] is not None else "")
        qrows.append([q["name"],"—" if q["measured"] is None else f"{q['measured']} {q['unit']}",ref or "Not specified",q["method"],q["status"]])
    story.append(Table(qrows,repeatRows=1,colWidths=[105,70,75,105,100],style=TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#17324a")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("FONTSIZE",(0,0),(-1,-1),7),("GRID",(0,0),(-1,-1),.25,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP"),("PADDING",(0,0),(-1,-1),4)])))
    story += [Spacer(1,12),Paragraph("Assumptions and limitations",styles["Heading2"]),Paragraph("Representative triolein and methyl oleate molecular weights are used. The reaction balance includes only oil, methanol, FAME, glycerol and unreacted reactants. It excludes catalyst, water, soaps and recovery/separation losses. A theoretical ceiling is not an expected practical yield. Quality values are never inferred; blank entries require laboratory testing. This report is not a conformity certificate.",styles["Normal"])]
    doc.build(story)
    return FileResponse(path,media_type="application/pdf",filename="biodiesel-analysis-report.pdf")
