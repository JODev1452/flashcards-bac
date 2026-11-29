import os
import pandas as pd
from pypdf import PdfReader
import streamlit as st

st.set_page_config(
    page_title="Mes Flashcards Bac D", page_icon="📚", layout="centered"
)
st.title("📚 Révisions Bac D — Générateur de Flashcards")

FICHIER_DB = "mes_fiches.csv"
COLONNES = ["matiere", "question", "reponse"]


def charger_fiches():
  if not os.path.exists(FICHIER_DB):
    donnees_depart = pd.DataFrame([
        {
            "matiere": "Maths",
            "question": "Dérivée de ln(u(x))",
            "reponse": "u'(x) / u(x)",
        },
        {
            "matiere": "Physique",
            "question": "Énergie d'un photon",
            "reponse": "E = h * nu",
        },
    ])
    donnees_depart.to_csv(FICHIER_DB, sep=";", index=False, encoding="utf-8")

  df_lu = pd.read_csv(FICHIER_DB, sep=";", encoding="utf-8")
  for col in COLONNES:
    if col not in df_lu.columns:
      df_lu[col] = ""
  return df_lu[COLONNES].dropna(how="all").fillna("")


def sauvegarder_fiches(df_a_sauver):
  df_propre = df_a_sauver[COLONNES].copy()
  for col in COLONNES:
    df_propre[col] = (
        df_propre[col].astype(str).str.replace(";", ",", regex=False).str.strip()
    )
  df_propre = df_propre.drop_duplicates().reset_index(drop=True)
  df_propre.to_csv(FICHIER_DB, sep=";", index=False, encoding="utf-8")
  return df_propre


def extraire_cartes_depuis_texte(texte, matiere):
  nouvelles_cartes = []
  matiere_propre = matiere.strip() if matiere.strip() else "Général"

  for ligne_brute in texte.splitlines():
    ligne = ligne_brute.strip()
    if " : " in ligne and len(ligne) > 15:
      notion_brute, definition_brute = ligne.split(" : ", 1)
      notion = notion_brute.strip("-•* \t")
      definition = definition_brute.strip()

      if 1 < len(notion) < 90 and len(definition) > 4:
        nouvelles_cartes.append({
            "matiere": matiere_propre,
            "question": f"Définis ou explique : {notion}",
            "reponse": definition,
        })

  return nouvelles_cartes


def extraire_texte_fichier(fichier_uploade):
  if fichier_uploade.name.lower().endswith(".txt"):
    return fichier_uploade.read().decode("utf-8", errors="ignore")

  if fichier_uploade.name.lower().endswith(".pdf"):
    lecteur = PdfReader(fichier_uploade)
    morceaux = []
    for page in lecteur.pages:
      morceaux.append(page.extract_text() or "")
    return "\n".join(morceaux)

  return ""


df = charger_fiches()

# Barre latérale : Importation de cours et ajout manuel
with st.sidebar:
  st.header("📥 Importer une leçon")
  matiere_import = st.text_input("Matière du cours", value="SVT")
  fichier_cours = st.file_uploader(
      "Dépose ton cours (.txt ou .pdf)", type=["txt", "pdf"]
  )

  if st.button("Générer les flashcards", use_container_width=True):
    if fichier_cours is None:
      st.warning("Choisis d'abord un fichier .txt ou .pdf.")
    else:
      texte_complet = extraire_texte_fichier(fichier_cours)
      cartes_trouvees = extraire_cartes_depuis_texte(
          texte_complet, matiere_import
      )

      if cartes_trouvees:
        df_fusion = pd.concat(
            [df, pd.DataFrame(cartes_trouvees)], ignore_index=True
        )
        avant = len(df)
        df = sauvegarder_fiches(df_fusion)
        ajoutees = len(df) - avant
        st.session_state.message_flash = (
            f"{ajoutees} nouvelle(s) fiche(s) ajoutée(s) ({len(cartes_trouvees)}"
            " détectée(s))."
        )
        st.session_state.num_carte = 0
        st.session_state.afficher = False
        st.rerun()
      else:
        st.warning(
            "Aucune ligne au format 'Notion : définition' n'a été trouvée."
        )

  st.divider()
  st.header("✍️ Ajouter une fiche à la main")
  mat_manuelle = st.text_input("Matière", placeholder="Ex: Maths, SVT, Physique")
  q_manuelle = st.text_input("Question / Notion")
  r_manuelle = st.text_area("Réponse")

  if st.button("Ajouter cette fiche", use_container_width=True):
    if mat_manuelle.strip() and q_manuelle.strip() and r_manuelle.strip():
      nouvelle = pd.DataFrame([{
          "matiere": mat_manuelle.strip(),
          "question": q_manuelle.strip(),
          "reponse": r_manuelle.strip(),
      }])
      df = sauvegarder_fiches(pd.concat([df, nouvelle], ignore_index=True))
      st.session_state.message_flash = "Fiche enregistrée dans mes_fiches.csv."
      st.session_state.afficher = False
      st.rerun()
    else:
      st.warning("Remplis bien la matière, la question et la réponse.")

# Affichage d'un message de confirmation après rechargement
if "message_flash" in st.session_state and st.session_state.message_flash:
  st.success(st.session_state.message_flash)
  st.session_state.message_flash = ""

# Zone principale : Filtrage et révision
matieres_dispo = ["Toutes"] + sorted(
    [m for m in df["matiere"].unique() if str(m).strip()]
)
filtre = st.selectbox("Filtrer par matière :", matieres_dispo)

if filtre == "Toutes":
  df_filtre = df.reset_index(drop=True)
else:
  df_filtre = df[df["matiere"] == filtre].reset_index(drop=True)

if len(df_filtre) == 0:
  st.info("Aucune fiche disponible pour cette matière.")
else:
  if "num_carte" not in st.session_state or st.session_state.num_carte >= len(
      df_filtre
  ):
    st.session_state.num_carte = 0
  if "afficher" not in st.session_state:
    st.session_state.afficher = False

  carte_actuelle = df_filtre.iloc[st.session_state.num_carte]

  st.caption(
      f"Matière : **{carte_actuelle['matiere']}** | Fiche"
      f" {st.session_state.num_carte + 1} sur {len(df_filtre)}"
  )
  st.info(f"**Question :** {carte_actuelle['question']}")

  col1, col2 = st.columns(2)
  with col1:
    if st.button("👁️ Voir la réponse", use_container_width=True):
      st.session_state.afficher = True
  with col2:
    if st.button("Suivante ➡️", use_container_width=True):
      st.session_state.num_carte = (st.session_state.num_carte + 1) % len(
          df_filtre
      )
      st.session_state.afficher = False
      st.rerun()

  if st.session_state.afficher:
    st.success(f"**Réponse :** {carte_actuelle['reponse']}")