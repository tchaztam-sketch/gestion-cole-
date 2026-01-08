import streamlit as st
import sqlite3
import pandas as pd

# --- 1. CONFIGURATION DE LA BASE DE DONNÉES ---
def init_db():
    conn = sqlite3.connect('ecole.db')
    c = conn.cursor()
    # Table des élèves
    c.execute('''CREATE TABLE IF NOT EXISTS eleves 
                 (id INTEGER PRIMARY KEY, nom TEXT, classe TEXT)''')
    # Table des évaluations
    c.execute('''CREATE TABLE IF NOT EXISTS evaluations 
                 (id INTEGER PRIMARY KEY, eleve_id INTEGER, date TEXT, 
                  sourate TEXT, note INTEGER, commentaire TEXT)''')
    conn.commit()
    conn.close()

init_db()

# --- 2. INTERFACE UTILISATEUR ---
st.title("🕌 Système de Gestion - École Coranique")

menu = ["Directeur", "Enseignant", "Parent"]
choix = st.sidebar.selectbox("Menu d'accès", menu)

# --- ACCÈS DIRECTEUR ---
if choix == "Directeur":
    st.subheader("Gestion Administrative")
    nom = st.text_input("Nom de l'élève")
    classe = st.text_input("Classe (ex: Niveau 1)")
    
    if st.button("Inscrire l'élève"):
        conn = sqlite3.connect('ecole.db')
        c = conn.cursor()
        c.execute("INSERT INTO eleves (nom, classe) VALUES (?, ?)", (nom, classe))
        conn.commit()
        st.success(f"{nom} a été inscrit avec succès !")

# --- ACCÈS ENSEIGNANT ---
elif choix == "Enseignant":
    st.subheader("Suivi des élèves")
    
    # Récupérer la liste des élèves
    conn = sqlite3.connect('ecole.db')
    df_eleves = pd.read_sql_query("SELECT * FROM eleves", conn)
    conn.close()

    if not df_eleves.empty:
        nom_eleve = st.selectbox("Choisir l'élève", df_eleves['nom'])
        eleve_id = df_eleves[df_eleves['nom'] == nom_eleve]['id'].values[0]
        
        sourate = st.text_input("Sourate / Versets étudiés")
        note = st.slider("Qualité de la récitation (0 à 10)", 0, 10, 8)
        com = st.text_area("Observations")
        
        if st.button("Enregistrer l'évaluation"):
            conn = sqlite3.connect('ecole.db')
            c = conn.cursor()
            c.execute("INSERT INTO evaluations (eleve_id, date, sourate, note, commentaire) VALUES (?, date('now'), ?, ?, ?)", 
                      (int(eleve_id), sourate, note, com))
            conn.commit()
            st.success("Évaluation enregistrée !")
    else:
        st.warning("Aucun élève inscrit pour le moment.")

# --- ACCÈS PARENT ---
elif choix == "Parent":
    st.subheader("Espace Famille")
    search = st.text_input("Entrez le nom de votre enfant pour voir son suivi")
    
    if search:
        conn = sqlite3.connect('ecole.db')
        query = f"""
            SELECT date, sourate, note, commentaire 
            FROM evaluations 
            JOIN eleves ON evaluations.eleve_id = eleves.id 
            WHERE eleves.nom LIKE '%{search}%'
        """
        df_suivi = pd.read_sql_query(query, conn)
        conn.close()
        
        if not df_suivi.empty:
            st.write(f"Progrès de {search} :")
            st.table(df_suivi)
        else:
            st.info("Aucune donnée trouvée pour ce nom.")