import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# --- 1. SETĂRI PAGINĂ ---
st.set_page_config(layout="wide", page_title="Service Auto", page_icon="🛠️")

DB_PATH = "service_auto.db"

# --- 2. CONEXIUNE ȘI INIȚIALIZARE BAZĂ DE DATE (SQLite) ---
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS Clienti (
            ClientID INTEGER PRIMARY KEY AUTOINCREMENT,
            Nume TEXT NOT NULL,
            Prenume TEXT NOT NULL,
            Telefon TEXT UNIQUE,
            Email TEXT UNIQUE
        );

        CREATE TABLE IF NOT EXISTS Mecanici (
            MecanicID INTEGER PRIMARY KEY AUTOINCREMENT,
            Nume TEXT NOT NULL,
            Prenume TEXT NOT NULL,
            Specializare TEXT,
            Salariu REAL
        );

        CREATE TABLE IF NOT EXISTS Piese (
            PiesaID INTEGER PRIMARY KEY AUTOINCREMENT,
            Denumire TEXT NOT NULL,
            Producator TEXT,
            Pret REAL,
            Stoc INTEGER
        );

        CREATE TABLE IF NOT EXISTS Masini (
            MasinaID INTEGER PRIMARY KEY AUTOINCREMENT,
            ClientID INTEGER NOT NULL,
            NumarInmatriculare TEXT UNIQUE NOT NULL,
            Marca TEXT,
            Model TEXT,
            AnFabricatie INTEGER,
            FOREIGN KEY (ClientID) REFERENCES Clienti(ClientID)
        );

        CREATE TABLE IF NOT EXISTS Interventii (
            InterventieID INTEGER PRIMARY KEY AUTOINCREMENT,
            MasinaID INTEGER NOT NULL,
            MecanicID INTEGER NOT NULL,
            DataInterventie TEXT,
            CostManopera REAL,
            Descriere TEXT,
            FOREIGN KEY (MasinaID) REFERENCES Masini(MasinaID),
            FOREIGN KEY (MecanicID) REFERENCES Mecanici(MecanicID)
        );

        CREATE TABLE IF NOT EXISTS Piese_Interventii (
            PiesaInterventieID INTEGER PRIMARY KEY AUTOINCREMENT,
            PiesaID INTEGER NOT NULL,
            InterventieID INTEGER NOT NULL,
            CantitateFolosita INTEGER,
            UNIQUE (PiesaID, InterventieID),
            FOREIGN KEY (PiesaID) REFERENCES Piese(PiesaID),
            FOREIGN KEY (InterventieID) REFERENCES Interventii(InterventieID)
        );
    """)

    # Populăm baza de date doar dacă este goală (la prima pornire)
    cursor.execute("SELECT COUNT(*) FROM Clienti;")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO Clienti (Nume, Prenume, Telefon, Email) VALUES (?, ?, ?, ?)",
            [
                ('Popescu', 'Ion', '0722111222', 'ion.popescu@email.com'),
                ('Ionescu', 'Maria', '0733111333', 'maria.ionescu@email.com'),
                ('Radu', 'Andrei', '0744111444', 'andrei.radu@email.com'),
                ('Dumitrescu', 'Elena', '0755111555', 'elena.dumitrescu@email.com'),
                ('Georgescu', 'Mihai', '0766111666', 'mihai.georgescu@email.com'),
            ]
        )
        cursor.executemany(
            "INSERT INTO Mecanici (Nume, Prenume, Specializare, Salariu) VALUES (?, ?, ?, ?)",
            [
                ('Stan', 'Vasile', 'Motor', 4500.00),
                ('Marin', 'Marian', 'Electrica', 4500.00),
                ('Gheorghe', 'Florin', 'Tinichigerie', 3800.00),
                ('Dobre', 'Alexandru', 'Diagnoza', 4700.00),
                ('Tudor', 'Cristian', 'Suspensie si Frane', 4100.00),
            ]
        )
        cursor.executemany(
            "INSERT INTO Piese (Denumire, Producator, Pret, Stoc) VALUES (?, ?, ?, ?)",
            [
                ('Filtru Ulei', 'Bosch', 50.00, 70),
                ('Placute Frana', 'Brembo', 150.00, 20),
                ('Baterie 12V 74Ah', 'Varta', 350.00, 10),
                ('Bec Far H7', 'Philips', 25.00, 100),
                ('Ulei Motor 5W-30', 'Castrol', 180.00, 30),
            ]
        )
        cursor.executemany(
            "INSERT INTO Masini (ClientID, NumarInmatriculare, Marca, Model, AnFabricatie) VALUES (?, ?, ?, ?, ?)",
            [
                (1, 'B-10-ABC', 'Dacia', 'Logan', 2015),
                (1, 'B-20-DEF', 'Volkswagen', 'Golf', 2018),
                (2, 'CJ-30-GHI', 'Ford', 'Focus', 2020),
                (3, 'TM-40-JKL', 'Toyota', 'Corolla', 2019),
                (4, 'B-50-MNO', 'Skoda', 'Octavia', 2021),
            ]
        )
        cursor.executemany(
            "INSERT INTO Interventii (MasinaID, MecanicID, DataInterventie, CostManopera, Descriere) VALUES (?, ?, ?, ?, ?)",
            [
                (1, 1, '2023-10-15', 150.00, 'Revizie anuala - Schimb ulei si filtre'),
                (3, 2, '2023-10-18', 200.00, 'Inlocuire baterie si verificare instalatie electrica'),
                (4, 1, '2023-10-20', 300.00, 'Inlocuire placute frana fata'),
                (2, 2, '2023-10-22', 100.00, 'Inlocuire bec far stanga'),
                (5, 3, '2023-11-05', 250.00, 'Verificare si inlocuire placute frana spate'),
            ]
        )
        cursor.executemany(
            "INSERT INTO Piese_Interventii (PiesaID, InterventieID, CantitateFolosita) VALUES (?, ?, ?)",
            [
                (1, 1, 1),
                (5, 1, 1),
                (3, 2, 1),
                (2, 3, 1),
                (4, 4, 2),
            ]
        )
        conn.commit()
    conn.close()

init_db()

@st.cache_data(ttl=5)
def incarca_tabel(query, params=None):
    conn = get_connection()
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

# --- 3. BARĂ LATERALĂ (SIDEBAR) ---
with st.sidebar:
    st.markdown("<h1 style='text-align: center; font-size: 60px;'>🏎️</h1>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align: center;'>Admin Panel</h2>", unsafe_allow_html=True)
    st.divider()
    st.info("Sistem intern de gestiune pentru evidența clienților, mașinilor și intervențiilor.")

# --- 4. ZONA PRINCIPALĂ ---
st.title("🛠️ Gestiune Service Auto")
st.markdown("Selectează o secțiune de mai jos pentru a gestiona clienții, mașinile, intervențiile și rapoartele service-ului.")

tab_clienti, tab_masini, tab_interventii, tab_simple, tab_complexe = st.tabs([
    "👥 Gestiune Clienți",
    "🚙 Gestiune Mașini",
    "🔧 Gestiune Intervenții",
    "📋 Evidențe & Istoric",
    "📊 Rapoarte & Statistici"
])

# =========================================================================
# TAB 1: GESTIUNE CLIENȚI
# =========================================================================
with tab_clienti:
    st.subheader("Lista Clienților")
    try:
        df_clienti = incarca_tabel("SELECT * FROM Clienti;")
        st.dataframe(df_clienti, use_container_width=True, hide_index=True)
    except Exception as e:
        st.error(f"Eroare la încărcarea clienților: {e}")
        df_clienti = pd.DataFrame()

    st.divider()
    col_add, col_upd, col_del = st.columns(3)

    with col_add:
        with st.container(border=True):
            st.markdown("#### ➕ Adaugă Client")
            with st.form("form_add_client", clear_on_submit=True):
                nume = st.text_input("Nume *")
                prenume = st.text_input("Prenume *")
                telefon = st.text_input("Telefon *")
                email = st.text_input("Email *")
                if st.form_submit_button("Salvează Client", type="primary", use_container_width=True):
                    if nume and prenume and telefon and email:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute(
                                "INSERT INTO Clienti (Nume, Prenume, Telefon, Email) VALUES (?, ?, ?, ?)",
                                (nume, prenume, telefon, email)
                            )
                            conn.commit()
                            conn.close()
                            st.success("✅ Client adăugat!")
                            st.cache_data.clear()
                            st.rerun()
                        except Exception as e:
                            st.error(f"Eroare: {e}")
                    else:
                        st.warning("⚠️ Completează toate câmpurile.")

    with col_upd:
        with st.container(border=True):
            st.markdown("#### ✏️ Modifică Client")
            if not df_clienti.empty:
                optiuni_c = [f"{r['ClientID']} - {r['Nume']} {r['Prenume']}" for _, r in df_clienti.iterrows()]
                client_upd = st.selectbox("Selectează clientul:", optiuni_c, key="upd_c_sel")
                cid_upd = int(client_upd.split(" - ")[0])
                rand_c = df_clienti[df_clienti['ClientID'] == cid_upd].iloc[0]

                with st.form("form_upd_client"):
                    nou_tel = st.text_input("Telefon nou", value=str(rand_c['Telefon']))
                    nou_email = st.text_input("Email nou", value=str(rand_c['Email']))
                    if st.form_submit_button("Actualizează Date", type="primary", use_container_width=True):
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute(
                                "UPDATE Clienti SET Telefon = ?, Email = ? WHERE ClientID = ?",
                                (nou_tel, nou_email, cid_upd)
                            )
                            conn.commit()
                            conn.close()
                            st.success("✅ Date actualizate!")
                            st.cache_data.clear()
                            st.rerun()
                        except Exception as e:
                            st.error(f"Eroare: {e}")

    with col_del:
        with st.container(border=True):
            st.markdown("#### 🗑️ Șterge Client")
            if not df_clienti.empty:
                optiuni_del_c = [f"{r['ClientID']} - {r['Nume']} {r['Prenume']}" for _, r in df_clienti.iterrows()]
                client_del = st.selectbox("Selectează clientul de șters:", optiuni_del_c, key="del_c_sel")
                cid_del = int(client_del.split(" - ")[0])

                if st.button("Șterge Clientul", type="secondary", use_container_width=True):
                    try:
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("DELETE FROM Clienti WHERE ClientID = ?", (cid_del,))
                        conn.commit()
                        conn.close()
                        st.success("✅ Client șters!")
                        st.cache_data.clear()
                        st.rerun()
                    except Exception:
                        st.error("❌ Nu poți șterge acest client deoarece are mașini înregistrate în sistem.")

# =========================================================================
# TAB 2: GESTIUNE MAȘINI
# =========================================================================
with tab_masini:
    st.subheader("Lista Mașinilor Înregistrate")
    try:
        query_masini = """
            SELECT M.MasinaID, C.Nume || ' ' || C.Prenume AS Proprietar,
                   M.NumarInmatriculare, M.Marca, M.Model, M.AnFabricatie
            FROM Masini M
            INNER JOIN Clienti C ON M.ClientID = C.ClientID;
        """
        df_masini = incarca_tabel(query_masini)
        st.dataframe(df_masini, use_container_width=True, hide_index=True)
    except Exception as e:
        st.error(f"Eroare la încărcarea mașinilor: {e}")
        df_masini = pd.DataFrame()

    st.divider()
    col_m_add, col_m_upd, col_m_del = st.columns(3)

    with col_m_add:
        with st.container(border=True):
            st.markdown("#### ➕ Adaugă Mașină")
            if not df_clienti.empty:
                optiuni_prop = [f"{r['ClientID']} - {r['Nume']} {r['Prenume']}" for _, r in df_clienti.iterrows()]
                with st.form("form_add_masina", clear_on_submit=True):
                    prop_sel = st.selectbox("Proprietar", optiuni_prop)
                    nr_inm = st.text_input("Nr. Înmatriculare * (ex: B-99-ABC)")
                    marca = st.text_input("Marca *")
                    model = st.text_input("Model *")
                    an = st.number_input("An Fabricație", min_value=1990, max_value=2026, value=2020, step=1)
                    if st.form_submit_button("Salvează Mașină", type="primary", use_container_width=True):
                        if nr_inm and marca and model:
                            try:
                                cid = int(prop_sel.split(" - ")[0])
                                conn = get_connection()
                                cursor = conn.cursor()
                                cursor.execute(
                                    "INSERT INTO Masini (ClientID, NumarInmatriculare, Marca, Model, AnFabricatie) VALUES (?, ?, ?, ?, ?)",
                                    (cid, nr_inm, marca, model, an)
                                )
                                conn.commit()
                                conn.close()
                                st.success("✅ Mașină adăugată!")
                                st.cache_data.clear()
                                st.rerun()
                            except Exception as e:
                                st.error(f"Eroare: {e}")
                        else:
                            st.warning("⚠️ Completează câmpurile obligatorii.")

    with col_m_upd:
        with st.container(border=True):
            st.markdown("#### ✏️ Modifică Mașină")
            if not df_masini.empty:
                optiuni_m = [f"{r['MasinaID']} - {r['NumarInmatriculare']} ({r['Marca']})" for _, r in df_masini.iterrows()]
                masina_upd = st.selectbox("Selectează mașina:", optiuni_m, key="upd_m_sel")
                mid_upd = int(masina_upd.split(" - ")[0])
                rand_m = df_masini[df_masini['MasinaID'] == mid_upd].iloc[0]

                with st.form("form_upd_masina"):
                    nou_nr = st.text_input("Nr. Înmatriculare nou", value=str(rand_m['NumarInmatriculare']))
                    nou_an = st.number_input("An Fabricație nou", min_value=1990, max_value=2026, value=int(rand_m['AnFabricatie']), step=1)
                    if st.form_submit_button("Actualizează Mașină", type="primary", use_container_width=True):
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute(
                                "UPDATE Masini SET NumarInmatriculare = ?, AnFabricatie = ? WHERE MasinaID = ?",
                                (nou_nr, nou_an, mid_upd)
                            )
                            conn.commit()
                            conn.close()
                            st.success("✅ Mașină actualizată!")
                            st.cache_data.clear()
                            st.rerun()
                        except Exception as e:
                            st.error(f"Eroare: {e}")

    with col_m_del:
        with st.container(border=True):
            st.markdown("#### 🗑️ Șterge Mașină")
            if not df_masini.empty:
                optiuni_del_m = [f"{r['MasinaID']} - {r['NumarInmatriculare']} ({r['Marca']})" for _, r in df_masini.iterrows()]
                masina_del = st.selectbox("Selectează mașina de șters:", optiuni_del_m, key="del_m_sel")
                mid_del = int(masina_del.split(" - ")[0])

                if st.button("Șterge Mașina", type="secondary", use_container_width=True):
                    try:
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("DELETE FROM Masini WHERE MasinaID = ?", (mid_del,))
                        conn.commit()
                        conn.close()
                        st.success("✅ Mașină ștearsă!")
                        st.cache_data.clear()
                        st.rerun()
                    except Exception:
                        st.error("❌ Nu poți șterge această mașină deoarece are intervenții înregistrate în istoric.")

# =========================================================================
# TAB 3: GESTIUNE INTERVENȚII
# =========================================================================
with tab_interventii:
    st.subheader("Lista Intervențiilor (Reparații în Service)")
    try:
        query_interv = """
            SELECT I.InterventieID,
                   M.NumarInmatriculare, M.Marca, M.Model,
                   Mec.Nume || ' ' || Mec.Prenume AS Mecanic,
                   I.DataInterventie, I.CostManopera, I.Descriere
            FROM Interventii I
            INNER JOIN Masini M ON I.MasinaID = M.MasinaID
            INNER JOIN Mecanici Mec ON I.MecanicID = Mec.MecanicID;
        """
        df_interv = incarca_tabel(query_interv)
        df_mecanici = incarca_tabel("SELECT MecanicID, Nume, Prenume, Specializare FROM Mecanici;")
        st.dataframe(df_interv, use_container_width=True, hide_index=True)
    except Exception as e:
        st.error(f"Eroare la încărcarea intervențiilor: {e}")
        df_interv = pd.DataFrame()
        df_mecanici = pd.DataFrame()

    st.divider()
    col_i_add, col_i_upd, col_i_del = st.columns(3)

    with col_i_add:
        with st.container(border=True):
            st.markdown("#### ➕ Înregistrează Intervenție")
            if not df_masini.empty and not df_mecanici.empty:
                optiuni_masini_i = [f"{r['MasinaID']} - {r['NumarInmatriculare']} ({r['Marca']})" for _, r in df_masini.iterrows()]
                optiuni_mec_i = [f"{r['MecanicID']} - {r['Nume']} {r['Prenume']} ({r['Specializare']})" for _, r in df_mecanici.iterrows()]

                with st.form("form_add_interv", clear_on_submit=True):
                    masina_sel = st.selectbox("Mașina", optiuni_masini_i)
                    mecanic_sel = st.selectbox("Mecanic alocat", optiuni_mec_i)
                    data_i = st.date_input("Data Intervenției", value=date.today())
                    cost_i = st.number_input("Cost Manoperă (RON)", min_value=0.0, value=150.0, step=10.0)
                    descriere_i = st.text_area("Descriere reparație *")

                    if st.form_submit_button("Salvează Intervenția", type="primary", use_container_width=True):
                        if descriere_i:
                            try:
                                mid = int(masina_sel.split(" - ")[0])
                                mecid = int(mecanic_sel.split(" - ")[0])
                                conn = get_connection()
                                cursor = conn.cursor()
                                cursor.execute(
                                    "INSERT INTO Interventii (MasinaID, MecanicID, DataInterventie, CostManopera, Descriere) VALUES (?, ?, ?, ?, ?)",
                                    (mid, mecid, str(data_i), cost_i, descriere_i)
                                )
                                conn.commit()
                                conn.close()
                                st.success("✅ Intervenție înregistrată!")
                                st.cache_data.clear()
                                st.rerun()
                            except Exception as e:
                                st.error(f"Eroare: {e}")
                        else:
                            st.warning("⚠️ Introdu descrierea reparației.")

    with col_i_upd:
        with st.container(border=True):
            st.markdown("#### ✏️ Modifică Intervenție")
            if not df_interv.empty:
                optiuni_i = [f"{r['InterventieID']} - {r['NumarInmatriculare']} ({r['DataInterventie']})" for _, r in df_interv.iterrows()]
                interv_upd = st.selectbox("Selectează intervenția:", optiuni_i, key="upd_i_sel")
                iid_upd = int(interv_upd.split(" - ")[0])
                rand_i = df_interv[df_interv['InterventieID'] == iid_upd].iloc[0]

                with st.form("form_upd_interv"):
                    nou_cost = st.number_input("Cost Manoperă nou (RON)", min_value=0.0, value=float(rand_i['CostManopera']), step=10.0)
                    noua_desc = st.text_area("Descriere nouă", value=str(rand_i['Descriere']))
                    if st.form_submit_button("Actualizează Intervenția", type="primary", use_container_width=True):
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute(
                                "UPDATE Interventii SET CostManopera = ?, Descriere = ? WHERE InterventieID = ?",
                                (nou_cost, noua_desc, iid_upd)
                            )
                            conn.commit()
                            conn.close()
                            st.success("✅ Intervenție actualizată!")
                            st.cache_data.clear()
                            st.rerun()
                        except Exception as e:
                            st.error(f"Eroare: {e}")

    with col_i_del:
        with st.container(border=True):
            st.markdown("#### 🗑️ Șterge Intervenție")
            if not df_interv.empty:
                optiuni_del_i = [f"{r['InterventieID']} - {r['NumarInmatriculare']} ({r['DataInterventie']})" for _, r in df_interv.iterrows()]
                interv_del = st.selectbox("Selectează intervenția de șters:", optiuni_del_i, key="del_i_sel")
                iid_del = int(interv_del.split(" - ")[0])

                if st.button("Șterge Intervenția", type="secondary", use_container_width=True):
                    try:
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("DELETE FROM Interventii WHERE InterventieID = ?", (iid_del,))
                        conn.commit()
                        conn.close()
                        st.success("✅ Intervenție ștearsă!")
                        st.cache_data.clear()
                        st.rerun()
                    except Exception:
                        st.error("❌ Nu poți șterge această intervenție deoarece are piese asociate.")

        st.divider()

        with st.container(border=True):
            st.markdown("#### 🔩 Asociază Piese la o Intervenție")
            try:
                df_piese = incarca_tabel("SELECT PiesaID, Denumire, Producator, Pret, Stoc FROM Piese;")
                if not df_interv.empty and not df_piese.empty:
                    optiuni_i_p = [
                        f"{r['InterventieID']} - {r['NumarInmatriculare']} ({str(r['Descriere'])[:35]})"
                        for _, r in df_interv.iterrows()
                    ]
                    optiuni_piese = [
                        f"{r['PiesaID']} - {r['Denumire']} ({r['Producator']} | {r['Pret']} RON)"
                        for _, r in df_piese.iterrows()
                    ]

                    with st.form("form_add_piesa_interv", clear_on_submit=True):
                        interv_p_sel = st.selectbox("Selectează Intervenția:", optiuni_i_p)
                        piesa_sel = st.selectbox("Selectează Piesa folosită:", optiuni_piese)
                        cantitate = st.number_input("Cantitate", min_value=1, max_value=20, value=1, step=1)

                        if st.form_submit_button("Adaugă Piesa la Intervenție", type="primary", use_container_width=True):
                            try:
                                iid = int(interv_p_sel.split(" - ")[0])
                                pid = int(piesa_sel.split(" - ")[0])
                                conn = get_connection()
                                cursor = conn.cursor()
                                cursor.execute(
                                    "INSERT INTO Piese_Interventii (PiesaID, InterventieID, CantitateFolosita) VALUES (?, ?, ?)",
                                    (pid, iid, cantitate)
                                )
                                conn.commit()
                                conn.close()
                                st.success("✅ Piesa a fost asociată intervenției!")
                                st.cache_data.clear()
                                st.rerun()
                            except Exception:
                                st.error("❌ Această piesă este deja asociată intervenției selectate.")
            except Exception as e:
                st.error(f"Eroare la încărcarea pieselor: {e}")

# =========================================================================
# TAB 4: EVIDENȚE & ISTORIC
# =========================================================================
with tab_simple:
    st.subheader("Evidențe și Istoric Service")

    with st.container(border=True):
        st.markdown("**🔎 Filtrare mașini după anul fabricației**")
        an_minim = st.slider("Selectează anul minim de fabricație:", min_value=2010, max_value=2025, value=2019)
        q6 = """
            SELECT Clienti.Nume, Clienti.Email, Masini.Marca, Masini.Model, Masini.AnFabricatie
            FROM Clienti
            INNER JOIN Masini ON Clienti.ClientID = Masini.ClientID
            WHERE Masini.AnFabricatie >= ?;
        """
        st.dataframe(incarca_tabel(q6, params=(an_minim,)), use_container_width=True, hide_index=True)

    col_s1, col_s2 = st.columns(2)

    with col_s1:
        with st.container(border=True):
            st.markdown("**👥 Mașinile fiecărui client**")
            q1 = """
                SELECT Clienti.Nume, Clienti.Prenume, Masini.NumarInmatriculare, Masini.Marca, Masini.Model
                FROM Clienti
                INNER JOIN Masini ON Clienti.ClientID = Masini.ClientID;
            """
            st.dataframe(incarca_tabel(q1), use_container_width=True, hide_index=True)

        with st.container(border=True):
            st.markdown("**👨‍🔧 Activitatea mecanicilor**")
            q3 = """
                SELECT Mecanici.Nume AS NumeMecanic, Mecanici.Specializare, Interventii.Descriere, Interventii.DataInterventie
                FROM Mecanici
                LEFT JOIN Interventii ON Mecanici.MecanicID = Interventii.MecanicID;
            """
            st.dataframe(incarca_tabel(q3), use_container_width=True, hide_index=True)

        with st.container(border=True):
            st.markdown("**🧾 Istoricul clienților (Facturier)**")
            q5 = """
                SELECT Clienti.Nume, Clienti.Telefon, Masini.Marca, Interventii.Descriere, Interventii.CostManopera
                FROM Clienti
                INNER JOIN Masini ON Clienti.ClientID = Masini.ClientID
                INNER JOIN Interventii ON Masini.MasinaID = Interventii.MasinaID;
            """
            st.dataframe(incarca_tabel(q5), use_container_width=True, hide_index=True)

    with col_s2:
        with st.container(border=True):
            st.markdown("**🚘 Istoricul reparațiilor per mașină**")
            q2 = """
                SELECT Masini.NumarInmatriculare, Interventii.Descriere, Interventii.DataInterventie
                FROM Masini
                INNER JOIN Interventii ON Masini.MasinaID = Interventii.MasinaID;
            """
            st.dataframe(incarca_tabel(q2), use_container_width=True, hide_index=True)

        with st.container(border=True):
            st.markdown("**🔩 Piesele folosite la fiecare reparație**")
            q4 = """
                SELECT Interventii.Descriere AS Reparatie, Piese.Denumire AS PiesaFolosita,
                       Piese_Interventii.CantitateFolosita, Piese.Pret
                FROM Interventii
                INNER JOIN Piese_Interventii ON Interventii.InterventieID = Piese_Interventii.InterventieID
                INNER JOIN Piese ON Piese_Interventii.PiesaID = Piese.PiesaID;
            """
            st.dataframe(incarca_tabel(q4), use_container_width=True, hide_index=True)

# =========================================================================
# TAB 5: RAPOARTE & STATISTICI
# =========================================================================
with tab_complexe:
    st.subheader("Rapoarte și Statistici Service")

    with st.container(border=True):
        st.markdown("**🔍 Căutare clienți după marca auto deținută**")
        df_marci = incarca_tabel("SELECT DISTINCT Marca FROM Masini;")
        lista_marci = df_marci['Marca'].tolist()
        marca_selectata = st.selectbox("Selectează marca auto:", lista_marci)
        qc_in = """
            SELECT Nume, Prenume, Telefon
            FROM Clienti
            WHERE ClientID IN (
                SELECT ClientID FROM Masini WHERE Marca = ?
            );
        """
        st.dataframe(incarca_tabel(qc_in, params=(marca_selectata,)), use_container_width=True, hide_index=True)

    with st.container(border=True):
        st.markdown("**🏆 Cea mai scumpă intervenție din service**")
        qc_max = """
            SELECT Descriere, DataInterventie, CostManopera
            FROM Interventii
            WHERE CostManopera = (SELECT MAX(CostManopera) FROM Interventii);
        """
        df_scumpa = incarca_tabel(qc_max)
        col_metric, col_tabel = st.columns([1, 2])
        with col_metric:
            pret_maxim = df_scumpa['CostManopera'].iloc[0] if not df_scumpa.empty else 0
            st.metric(label="Record Încasare", value=f"{pret_maxim} RON", delta="Manoperă")
        with col_tabel:
            st.dataframe(df_scumpa, use_container_width=True, hide_index=True)

    col_c1, col_c2 = st.columns(2)

    with col_c1:
        with st.container(border=True):
            st.markdown("**💰 Mecanicii cu salariu peste media service-ului**")
            qc_avg = """
                SELECT Nume, Prenume, Specializare, Salariu
                FROM Mecanici
                WHERE Salariu > (SELECT AVG(Salariu) FROM Mecanici);
            """
            st.dataframe(incarca_tabel(qc_avg), use_container_width=True, hide_index=True)

    with col_c2:
        with st.container(border=True):
            st.markdown("**🔧 Numărul total de reparații per mașină**")
            qc_count = """
                SELECT NumarInmatriculare, Marca, Model,
                       (SELECT COUNT(*) FROM Interventii WHERE Interventii.MasinaID = Masini.MasinaID) AS NumarReparatii
                FROM Masini;
            """
            st.dataframe(incarca_tabel(qc_count), use_container_width=True, hide_index=True)

    with st.container(border=True):
        st.markdown("**📈 Performanța mecanicilor (după totalul manoperei)**")
        prag_manopera = st.slider("Afișează mecanicii cu total manoperă mai mare decât (RON):", min_value=0, max_value=500, value=250, step=50)
        qc_having = """
            SELECT Mecanici.Nume, Mecanici.Prenume,
                   COUNT(Interventii.InterventieID) AS NumarInterventii,
                   SUM(Interventii.CostManopera) AS TotalManopera
            FROM Mecanici
            INNER JOIN Interventii ON Mecanici.MecanicID = Interventii.MecanicID
            GROUP BY Mecanici.Nume, Mecanici.Prenume
            HAVING SUM(Interventii.CostManopera) > ?;
        """
        st.dataframe(incarca_tabel(qc_having, params=(prag_manopera,)), use_container_width=True, hide_index=True)
