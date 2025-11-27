# app.py
import streamlit as st
import pdfplumber
import pandas as pd
import io

st.set_page_config(page_title="Contrôle documents", layout="wide")

st.title("🧾 Interface locale de contrôle de documents")

col1, col2 = st.columns(2)

with col1:
    pdf_file = st.file_uploader("📄 Importer le document PDF", type=["pdf"])

with col2:
    excel_file = st.file_uploader("📊 Importer le fichier Excel de référence", type=["xlsx", "xls"])

st.markdown("---")

pdf_text = ""
df_excel = None

# 1) Extraction texte PDF
if pdf_file is not None:
    st.subheader("Texte extrait du PDF")
    with pdfplumber.open(io.BytesIO(pdf_file.read())) as pdf:
        for page in pdf.pages:
            pdf_text += page.extract_text() + "\n"
    st.text_area("Contenu du PDF", pdf_text[:5000], height=200)

# 2) Lecture Excel
if excel_file is not None:
    st.subheader("Données Excel importées")
    df_excel = pd.read_excel(excel_file)
    st.dataframe(df_excel)

st.markdown("---")

st.subheader("🔍 Contrôle de cohérence")

nom_col_excel = st.text_input("Nom de la colonne Excel contenant le nom du client", value="Nom du Client")

if st.button("Lancer le contrôle"):
    if not pdf_text:
        st.error("Merci d'importer d'abord un PDF.")
    elif df_excel is None:
        st.error("Merci d'importer d'abord un Excel.")
    elif nom_col_excel not in df_excel.columns:
        st.error(f"La colonne '{nom_col_excel}' n'existe pas dans l'Excel.")
    else:
        # Exemple simple : vérifier que chaque nom client Excel est présent dans le PDF
        resultats = []
        texte_upper = pdf_text.upper()

        for _, row in df_excel.iterrows():
            nom = str(row[nom_col_excel])
            ok = nom.upper() in texte_upper
            resultats.append({"Nom": nom, "Présent dans PDF": "✅ Oui" if ok else "❌ Non"})

        df_res = pd.DataFrame(resultats)
        st.write("Résultats du contrôle :")
        st.dataframe(df_res)

        nb_ok = sum(r["Présent dans PDF"] == "✅ Oui" for r in resultats)
        nb_total = len(resultats)
        st.success(f"{nb_ok}/{nb_total} noms trouvés dans le PDF.")
