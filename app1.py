import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import io

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

st.set_page_config(page_title="Configurator Smart Mobilier Multi-Tipologie", layout="wide")

st.title("🛋️ Configurator Smart Mobilier (v6 Multi-Tipologie)")
st.caption("Generare automată tab-uri, cote gabarit, rețea Coloane x Rânduri, debitare, BOM și export PDF")

# ==========================================
# 1. CONSTANTE ȘI CATALOG DECORURI
# ==========================================
GROSIME_PAL = 18   # mm
ROST_USA = 3        # mm

CATALOG_EGGER = {
    "Stejar Hunton Natur (H2038 ST19)": 115.0,
    "Nuc Pacific Tabac (H3700 ST10)": 125.0,
    "Stejar Halifax Natur (H1180 ST37)": 145.0,
    "Alb Cratere (W980 ST9)": 65.0,
    "Alb Premium (W1000 ST9)": 75.0,
    "Gri Antracit (U999 ST9)": 85.0,
    "Negru Catifea (U999 PM)": 180.0,
    "Beton Chicago Deschis (F186 ST9)": 120.0,
    "Marmură Levanto Albă (F812 ST9)": 135.0
}

TIPURI_GLISIERE_BLUM = {
    "Blum TANDEMBOX Antaro (Soft-Close)": {"joc": 37, "pret_baza": 130.0},
    "Blum LEGRABOX Pure (Slim)": {"joc": 37, "pret_baza": 210.0},
    "Blum TANDEM Partial (Soft-Close)": {"joc": 26, "pret_baza": 70.0},
    "Blum MOVENTO (Syncro)": {"joc": 26, "pret_baza": 120.0},
    "Glisiere Telescopice Standard": {"joc": 25.4, "pret_baza": 35.0}
}

def calculeaza_lungime_glisiera(adancime_corp):
    lungimi = [270, 300, 350, 400, 450, 500, 550, 600, 650]
    ad_utila = adancime_corp - 15
    ret = 270
    for l in lungimi:
        if l <= ad_utila:
            ret = l
        else:
            break
    return ret

# ==========================================
# 2. DEFINIRE TAB-URI DINAMICE
# ==========================================
tab_gabarit, tab_ansamblu, tab_debitare, tab_bom, tab_cnc = st.tabs([
    "⚙️ 1. Tipologie, Gabarit & Grid (Coloane x Rânduri)",
    "🖼️ 2. Schiță Generală Ansamblu 2D",
    "📋 3. Listă Debitare Plăci",
    "📊 4. Deviz BOM & Costuri",
    "📐 5. Schițe Execuție CNC"
])

# ------------------------------------------
# TAB 1: TIPOLOGIE, COTE GABARIT & GRID
# ------------------------------------------
with tab_gabarit:
    st.subheader("📌 Configurare Tipologie, Dimensiuni de Gabarit & Rețea Structură")
    
    c_tip1, c_tip2 = st.columns(2)
    with c_tip1:
        tipologie = st.selectbox(
            "Selectează Tipologie Mobilier",
            ["Comodă / Stand TV", "Dulap / Dressing", "Bucătărie (Corp Bază / Sus)", "Riflaj Decorativ Perete"]
        )
    with c_tip2:
        decor_carcasa = st.selectbox("Decor Principal (PAL Egger)", list(CATALOG_EGGER.keys()), index=0)

    st.markdown("---")
    st.markdown("##### 📏 Dimensiuni Gabarit (mm)")
    c_dim1, c_dim2, c_dim3 = st.columns(3)

    if tipologie == "Comodă / Stand TV":
        L = c_dim1.number_input("Lungime Totală (L)", 600, 4000, 1800, 100)
        H = c_dim2.number_input("Înălțime Totală (H)", 300, 1200, 550, 50)
        A = c_dim3.number_input("Adâncime Totală (A)", 300, 900, 450, 10)
        h_soclu = st.number_input("Înălțime Picioare / Soclu (mm)", 0, 200, 80, 10)
        
    elif tipologie == "Dulap / Dressing":
        L = c_dim1.number_input("Lungime Totală (L)", 800, 4000, 2000, 100)
        H = c_dim2.number_input("Înălțime Totală (H)", 1500, 2800, 2200, 50)
        A = c_dim3.number_input("Adâncime Totală (A)", 400, 900, 600, 10)
        h_soclu = st.number_input("Înălțime Soclu (mm)", 60, 150, 80, 10)

    elif tipologie == "Bucătărie (Corp Bază / Sus)":
        tip_buc = st.radio("Tip Corp Bucătărie", ["Corp Bază (Cu Blat)", "Corp Sus (Suspendat)"], horizontal=True)
        if tip_buc == "Corp Bază (Cu Blat)":
            L = c_dim1.number_input("Lungime Totală (L)", 300, 2400, 1200, 50)
            H = c_dim2.number_input("Înălțime cu Blat (H)", 700, 1000, 860, 10)
            A = c_dim3.number_input("Adâncime Totală (A)", 500, 700, 600, 10)
            h_soclu = st.number_input("Înălțime Picioare Plastice (mm)", 80, 150, 100, 10)
        else:
            L = c_dim1.number_input("Lungime Totală (L)", 300, 2400, 1200, 50)
            H = c_dim2.number_input("Înălțime Corp Sus (H)", 400, 1200, 720, 10)
            A = c_dim3.number_input("Adâncime Corp Sus (A)", 280, 450, 350, 10)
            h_soclu = 0

    else:  # Riflaj Decorativ
        L = c_dim1.number_input("Lățime Perete (L)", 300, 5000, 1500, 100)
        H = c_dim2.number_input("Înălțime Riflaj (H)", 500, 3000, 2500, 50)
        A = c_dim3.number_input("Adâncime Șipcă (A)", 18, 100, 40, 5)
        h_soclu = 0

    st.markdown("---")
    st.markdown("##### 🧩 Compartimentare Rețea (Coloane x Rânduri)")
    
    c_grid1, c_grid2, c_grid3 = st.columns(3)
    
    if tipologie != "Riflaj Decorativ Perete":
        numar_coloane = c_grid1.number_input("Număr Coloane (Verticale)", min_value=1, max_value=8, value=3)
        numar_randuri = c_grid2.number_input("Număr Rânduri / Subdiviziuni", min_value=1, max_value=6, value=2)
        tip_fronturi = c_grid3.selectbox("Tipologie Închidere / Fronturi", ["Sertare Subdivizate", "Uși Balamale", "Rafturi Deschise"])
        
        tip_glisiera_selectat = st.selectbox("Model Glisieră Sertar (Dacă se aplică)", list(TIPURI_GLISIERE_BLUM.keys()))
        lungime_glisiera_mm = calculeaza_lungime_glisiera(A)
    else:
        latime_sipca = c_grid1.number_input("Lățime Șipcă Riflaj (mm)", 20, 100, 30, 5)
        pas_intre_sipci = c_grid2.number_input("Pas / Distanță Între Șipci (mm)", 10, 100, 30, 5)
        numar_coloane = max(1, int((L - pas_intre_sipci) / (latime_sipca + pas_intre_sipci)))
        numar_randuri = 1
        tip_fronturi = "Riflaj"
        tip_glisiera_selectat = list(TIPURI_GLISIERE_BLUM.keys())[0]
        lungime_glisiera_mm = 0
        st.info(f"💡 Număr calculat automat de șipci riflaj: **{numar_coloane} bucăți**")

# ==========================================
# 3. MOTOR CALCUL STRUCTURAL & DEBITARE
# ==========================================
piese = []
gauri_map = {}

h_corp_util = H - h_soclu
l_corp_util = L - (2 * GROSIME_PAL)
numar_pereti_int = numar_coloane - 1
l_comp_int = (l_corp_util - (numar_pereti_int * GROSIME_PAL)) / numar_coloane

if tipologie == "Riflaj Decorativ Perete":
    piese.append({"Piesă": "Panou Suport Spate", "Buc": 1, "Lungime (mm)": H, "Lățime (mm)": L, "Material": decor_carcasa})
    piese.append({"Piesă": "Șipci Riflaj Frontale", "Buc": numar_coloane, "Lungime (mm)": H, "Lățime (mm)": latime_sipca, "Material": decor_carcasa})
    gauri_map["Panou Suport Spate"] = []

else:
    # Structură carcasă
    piese.append({"Piesă": "Laterală Exterioară Stânga/Dreapta", "Buc": 2, "Lungime (mm)": h_corp_util, "Lățime (mm)": A, "Material": decor_carcasa})
    piese.append({"Piesă": "Blat / Fund Carcasă", "Buc": 2, "Lungime (mm)": round(l_corp_util, 1), "Lățime (mm)": A, "Material": decor_carcasa})
    piese.append({"Piesă": "Spate HDF 3mm", "Buc": 1, "Lungime (mm)": h_corp_util - 4, "Lățime (mm)": L - 4, "Material": "HDF 3mm"})

    if numar_pereti_int > 0:
        piese.append({"Piesă": "Perete Despărțitor Vertical", "Buc": numar_pereti_int, "Lungime (mm)": h_corp_util - (2 * GROSIME_PAL), "Lățime (mm)": A - 20, "Material": decor_carcasa})

    # Calcul Fronturi & Sertare
    l_front = (L - ((numar_coloane + 1) * ROST_USA)) / numar_coloane
    
    if tip_fronturi == "Sertare Subdivizate":
        h_front_s = (h_corp_util - ((numar_randuri + 1) * ROST_USA)) / numar_randuri
        piese.append({"Piesă": "Front Sertar", "Buc": numar_coloane * numar_randuri, "Lungime (mm)": round(h_front_s, 1), "Lățime (mm)": round(l_front, 1), "Material": decor_carcasa})
        
        joc_g = TIPURI_GLISIERE_BLUM[tip_glisiera_selectat]["joc"]
        l_spate_s = l_comp_int - joc_g - (2 * GROSIME_PAL)
        piese.append({"Piesă": "Laterală Sertar Lemn", "Buc": numar_coloane * numar_randuri * 2, "Lungime (mm)": lungime_glisiera_mm, "Lățime (mm)": 150, "Material": decor_carcasa})
        piese.append({"Piesă": "Spate/Față Sertar Lemn", "Buc": numar_coloane * numar_randuri * 2, "Lungime (mm)": round(l_spate_s, 1), "Lățime (mm)": 150, "Material": decor_carcasa})
        
    elif tip_fronturi == "Uși Balamale":
        h_front_u = h_corp_util - (2 * ROST_USA)
        piese.append({"Piesă": "Ușă Batantă", "Buc": numar_coloane, "Lungime (mm)": round(h_front_u, 1), "Lățime (mm)": round(l_front, 1), "Material": decor_carcasa})

    # ------------------------------------------
    # GĂURI CNC CORECTATE
    # ------------------------------------------
    gauri_map["Blat / Fund Carcasă"] = [
        {"x": 37, "y": 9, "d": 5, "prof": 12, "desc": "Fixare Laterală Stânga Spate"},
        {"x": A - 37, "y": 9, "d": 5, "prof": 12, "desc": "Fixare Laterală Stânga Față"},
        {"x": 37, "y": round(l_corp_util - 9, 1), "d": 5, "prof": 12, "desc": "Fixare Laterală Dreapta Spate"},
        {"x": A - 37, "y": round(l_corp_util - 9, 1), "d": 5, "prof": 12, "desc": "Fixare Laterală Dreapta Față"}
    ]

    gauri_laterala = [
        # Găuri structurale jos (Fund)
        {"x": 37, "y": 9, "d": 5, "prof": 12, "desc": "Prindere Fund (Spate - Jos)"},
        {"x": A - 37, "y": 9, "d": 5, "prof": 12, "desc": "Prindere Fund (Față - Jos)"},
        # Găuri structurale sus (Blat)
        {"x": 37, "y": round(h_corp_util - 9, 1), "d": 5, "prof": 12, "desc": "Prindere Blat (Spate - Sus)"},
        {"x": A - 37, "y": round(h_corp_util - 9, 1), "d": 5, "prof": 12, "desc": "Prindere Blat (Față - Sus)"}
    ]

    if tip_fronturi == "Sertare Subdivizate":
        h_sertar_pas = (h_corp_util - ((numar_randuri + 1) * ROST_USA)) / numar_randuri
        for r in range(numar_randuri):
            y_glisiera = round(ROST_USA + (r * (h_sertar_pas + ROST_USA)) + (h_sertar_pas / 2), 1)
            gauri_laterala.append({
                "x": 37, 
                "y": y_glisiera, 
                "d": 5, 
                "prof": 12, 
                "desc": f"Ghidaj Șină Glisieră - Sertar Rând {r + 1}"
            })

    gauri_map["Laterală Exterioară Stânga/Dreapta"] = gauri_laterala

df_piese = pd.DataFrame(piese)

# ==========================================
# 4. GENERARE DEVIZ BOM & COSTURI
# ==========================================
df_piese["Suprafață_mp"] = (df_piese["Lungime (mm)"] * df_piese["Lățime (mm)"] / 1_000_000) * df_piese["Buc"]
df_piese["Perimetru_m"] = ((df_piese["Lungime (mm)"] + df_piese["Lățime (mm)"]) * 2 / 1000) * df_piese["Buc"]

mp_pal = df_piese[df_piese["Material"] != "HDF 3mm"]["Suprafață_mp"].sum()
mp_hdf = df_piese[df_piese["Material"] == "HDF 3mm"]["Suprafață_mp"].sum()
cant_m = df_piese[df_piese["Material"] != "HDF 3mm"]["Perimetru_m"].sum() * 0.5

pret_pal = CATALOG_EGGER[decor_carcasa]
bom_items = [
    {"Categorie": "Plăci PAL", "Articol": f"PAL Egger 18mm ({decor_carcasa})", "Cantitate": round(mp_pal, 2), "UM": "mp", "Preț Unitar (RON)": pret_pal, "Valoare (RON)": round(mp_pal * pret_pal, 2)},
    {"Categorie": "Plăci HDF", "Articol": "Spate HDF 3mm", "Cantitate": round(mp_hdf, 2), "UM": "mp", "Preț Unitar (RON)": 20.0, "Valoare (RON)": round(mp_hdf * 20.0, 2)},
    {"Categorie": "Canturi", "Articol": "Cant ABS EGGER 0.8x22mm", "Cantitate": round(cant_m, 1), "UM": "m", "Preț Unitar (RON)": 3.5, "Valoare (RON)": round(cant_m * 3.5, 2)}
]

if tipologie != "Riflaj Decorativ Perete":
    if tip_fronturi == "Sertare Subdivizate":
        tot_sertare = numar_coloane * numar_randuri
        p_g = TIPURI_GLISIERE_BLUM[tip_glisiera_selectat]["pret_baza"]
        bom_items.append({"Categorie": "Feronerie", "Articol": f"Set Glisiere Blum L={lungime_glisiera_mm}mm", "Cantitate": tot_sertare, "UM": "set", "Preț Unitar (RON)": p_g, "Valoare (RON)": round(tot_sertare * p_g, 2)})
    elif tip_fronturi == "Uși Balamale":
        tot_balamale = numar_coloane * 2
        bom_items.append({"Categorie": "Feronerie", "Articol": "Balamale Blum CLIP top BLUMOTION", "Cantitate": tot_balamale, "UM": "buc", "Preț Unitar (RON)": 16.5, "Valoare (RON)": round(tot_balamale * 16.5, 2)})

    bom_items.append({"Categorie": "Organe Asamblare", "Articol": "Euroșuruburi Confirmator Ø7x50mm", "Cantitate": 16 + (numar_pereti_int * 4), "UM": "buc", "Preț Unitar (RON)": 0.35, "Valoare (RON)": round((16 + numar_pereti_int * 4) * 0.35, 2)})

df_bom = pd.DataFrame(bom_items)
cost_total_proiect = df_bom["Valoare (RON)"].sum()

# ==========================================
# 5. SCHIȚE 2D & DESENARE ANSAMBLU
# ==========================================
def deseneaza_ansamblu_2d(L, H, h_soclu, tipologia_corp, num_col, num_rand, tip_fr):
    fig, ax = plt.subplots(figsize=(10, 4.8))
    
    if h_soclu > 0:
        ax.add_patch(patches.Rectangle((10, 0), L - 20, h_soclu, facecolor='#7f8c8d', edgecolor='black'))
        ax.text(L/2, h_soclu/2, f"Soclu / Picioare ({h_soclu} mm)", ha='center', va='center', color='white', fontsize=8)

    y_baza = h_soclu
    h_c = H - h_soclu
    ax.add_patch(patches.Rectangle((0, y_baza), L, h_c, linewidth=2, edgecolor='#2c3e50', facecolor='#ecf0f1'))

    if tipologia_corp == "Riflaj Decorativ Perete":
        w_s = latime_sipca
        pas = pas_intre_sipci
        for i in range(num_col):
            x_s = i * (w_s + pas)
            ax.add_patch(patches.Rectangle((x_s, 0), w_s, H, facecolor='#d35400', edgecolor='black'))
    else:
        w_front = (L - (num_col + 1) * ROST_USA) / num_col
        h_front = (h_c - (num_rand + 1) * ROST_USA) / num_rand if tip_fr == "Sertare Subdivizate" else (h_c - 2 * ROST_USA)
        n_loop_r = num_rand if tip_fr == "Sertare Subdivizate" else 1

        for c in range(num_col):
            x_f = ROST_USA + c * (w_front + ROST_USA)
            for r in range(n_loop_r):
                y_f = y_baza + ROST_USA + r * (h_front + ROST_USA)
                ax.add_patch(patches.Rectangle((x_f, y_f), w_front, h_front, facecolor='#3498db', alpha=0.35, edgecolor='#2980b9', linewidth=1.2, linestyle='--'))
                ax.plot(x_f + w_front/2, y_f + h_front/2, marker='o', markersize=4, color='#2c3e50')
                ax.text(x_f + w_front/2, y_f + h_front/2 + 12, f"C{c+1}-R{r+1}", fontsize=7, ha='center', color='#2c3e50')

    ax.set_xlim(-50, L + 50)
    ax.set_ylim(-30, H + 40)
    ax.set_aspect('equal')
    plt.title(f"Schiță Ansamblu {tipologia_corp} ({L} x {H} mm) | Grid: {num_col} Coloane x {num_rand} Rânduri", fontsize=10, fontweight='bold')
    plt.axis('off')
    return fig

# ==========================================
# 6. EXPORT PDF REPORTLAB
# ==========================================
def genereaza_pdf_executie():
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=16, textColor=colors.HexColor('#2c3e50'), spaceAfter=10)
    subtitle_style = ParagraphStyle('SubTitleStyle', parent=styles['Heading2'], fontSize=10, textColor=colors.HexColor('#34495e'), spaceAfter=8)

    story.append(Paragraph("📐 DOSAR TEHNIC DE EXECUȚIE MOBILIER - EGGER & BLUM", title_style))
    story.append(Paragraph(f"<b>Tipologie:</b> {tipologie} | <b>Gabarit:</b> {L}x{H}x{A} mm | <b>Grid:</b> {numar_coloane} Coloane x {numar_randuri} Rânduri", subtitle_style))
    story.append(Spacer(1, 10))
    
    fig_ans = deseneaza_ansamblu_2d(L, H, h_soclu, tipologie, numar_coloane, numar_randuri, tip_fronturi if tipologie != "Riflaj Decorativ Perete" else "Riflaj")
    img_buf = io.BytesIO()
    fig_ans.savefig(img_buf, format='png', bbox_inches='tight', dpi=150)
    plt.close(fig_ans)
    img_buf.seek(0)
    
    story.append(Paragraph("<b>1. Schiță Ansamblu General</b>", subtitle_style))
    story.append(Image(img_buf, width=520, height=220))
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("<b>2. Bill of Materials (BOM List)</b>", subtitle_style))
    bom_data = [df_bom.columns.tolist()] + df_bom.values.tolist()
    t_bom = Table(bom_data, colWidths=[100, 210, 60, 40, 90, 90])
    t_bom.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
    ]))
    story.append(t_bom)
    story.append(Spacer(1, 10))
    story.append(Paragraph(f"<b>COST TOTAL ESTIMAT: {round(cost_total_proiect, 2)} RON</b>", title_style))

    doc.build(story)
    buffer.seek(0)
    return buffer

# ==========================================
# 7. RANDARE UI STREAMLIT
# ==========================================
with tab_ansamblu:
    st.subheader("🖼️ Schiță Vizuală Generală Ansamblu 2D")
    fig_main = deseneaza_ansamblu_2d(L, H, h_soclu, tipologie, numar_coloane, numar_randuri, tip_fronturi if tipologie != "Riflaj Decorativ Perete" else "Riflaj")
    st.pyplot(fig_main)

with tab_debitare:
    st.subheader("📋 Tablou Listă Debitare Plăci")
    st.dataframe(df_piese[["Piesă", "Buc", "Lungime (mm)", "Lățime (mm)", "Material"]], use_container_width=True)

with tab_bom:
    st.subheader("📊 Deviz BOM & Generare Dosar Tehnic")
    st.dataframe(df_bom, use_container_width=True)
    
    col_b1, col_b2 = st.columns(2)
    col_b1.metric("COST TOTAL ESTIMAT PROIECT", f"{round(cost_total_proiect, 2)} RON")
    
    pdf_data = genereaza_pdf_executie()
    col_b2.download_button(
        label="📄 Descarcă Dosar Tehnic PDF (A4 Egger & Blum)",
        data=pdf_data,
        file_name=f"Dosar_Tehnic_{tipologie.replace(' ', '_')}.pdf",
        mime="application/pdf"
    )

with tab_cnc:
    st.subheader("📐 Schițe 2D CNC & Coordonate Găurire")
    for p_name, gauri in gauri_map.items():
        st.markdown(f"**Piesă: {p_name}**")
        if len(gauri) > 0:
            st.dataframe(pd.DataFrame(gauri), use_container_width=True)
        else:
            st.write("Fără găuriri CNC speciale necesare.")
