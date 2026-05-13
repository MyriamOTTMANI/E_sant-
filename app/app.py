import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from db import (
    get_user_by_credentials,
    get_admin_stats,
    get_all_users,
    get_recent_appointments,
    get_doctor_stats,
    get_doctor_appointments,
    get_doctor_patients,
    get_patient_profile,
    get_patient_appointments,
    get_patient_record,
    get_patient_notes,
    update_patient_password_vulnerable,
    cancel_patient_appointment_vulnerable,
    add_user,
    update_user
)

st.set_page_config(
    page_title="E-Santé",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ---------------------------
# STYLE
# ---------------------------
def load_css():
    st.markdown("""
    <style>
        .stApp {
            background-color: #f6f8fb;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1200px;
        }

        h1, h2, h3 {
            color: #1f2937;
        }

        div[data-testid="stForm"] {
            background: white;
            padding: 1.4rem;
            border-radius: 18px;
            border: 1px solid #e9eef5;
            box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08);
        }

        div[data-testid="stMetric"] {
            background: white;
            border-radius: 18px;
            padding: 12px;
            border: 1px solid #e9eef5;
            box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08);
        }

        .section-card {
            background: white;
            border-radius: 18px;
            padding: 1.2rem 1.2rem 1rem 1.2rem;
            border: 1px solid #e9eef5;
            box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08);
            margin-bottom: 1rem;
        }

        .hero-card {
            background: linear-gradient(135deg, #0f766e, #14b8a6);
            color: white;
            border-radius: 22px;
            padding: 1.5rem;
            box-shadow: 0 14px 38px rgba(15, 118, 110, 0.22);
            margin-bottom: 1rem;
        }

        .hero-title {
            font-size: 2rem;
            font-weight: 700;
            margin-bottom: 0.3rem;
        }

        .hero-subtitle {
            font-size: 1rem;
            opacity: 0.95;
        }

        .info-card {
            background: white;
            border-radius: 18px;
            padding: 1.2rem;
            border: 1px solid #e9eef5;
            box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08);
        }

        .info-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.8rem;
        }

        .info-item {
            background: #f8fafc;
            padding: 0.8rem 1rem;
            border-radius: 14px;
            border: 1px solid #eef2f7;
        }

        .info-label {
            font-size: 0.85rem;
            color: #64748b;
            margin-bottom: 0.2rem;
        }

        .info-value {
            font-size: 1rem;
            font-weight: 600;
            color: #111827;
        }

        div.stButton > button {
            background-color: #0f766e;
            color: white;
            border: none;
            border-radius: 12px;
            padding: 0.6rem 1rem;
            box-shadow: 0 8px 20px rgba(15, 118, 110, 0.20);
        }

        div.stButton > button:hover {
            background-color: #0d9488;
            color: white;
        }
    </style>
    """, unsafe_allow_html=True)


# ---------------------------
# HELPERS
# ---------------------------
def to_dataframe(data, date_cols=None):
    if not data:
        return pd.DataFrame()

    df = pd.DataFrame(data)

    if date_cols:
        for col in date_cols:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col]).dt.strftime("%d/%m/%Y %H:%M")

    return df


def render_hero(title, subtitle):
    st.markdown(f"""
    <div class="hero-card">
        <div class="hero-title">{title}</div>
        <div class="hero-subtitle">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)


def render_profile_card(profile):
    st.markdown(f"""
    <div class="info-card">
        <div class="info-grid">
            <div class="info-item">
                <div class="info-label">Nom complet</div>
                <div class="info-value">{profile.get('full_name', '-')}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Nom d'utilisateur</div>
                <div class="info-value">{profile.get('username', '-')}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Email</div>
                <div class="info-value">{profile.get('email', '-')}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Téléphone</div>
                <div class="info-value">{profile.get('phone', '-') or '-'}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Groupe sanguin</div>
                <div class="info-value">{profile.get('blood_type', '-') or '-'}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Spécialité</div>
                <div class="info-value">{profile.get('specialty', '-') or '-'}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def logout():
    st.session_state.logged_in = False
    st.session_state.user = None
    st.rerun()


# ---------------------------
# LOGIN
# ---------------------------
def login_page():
    col1, col2, col3 = st.columns([1, 1.2, 1])

    with col2:
        render_hero("E-Santé", "Plateforme médicale sécurisée — connexion à votre espace")

        with st.form("login_form"):
            st.subheader("Connexion")
            username = st.text_input("Nom d'utilisateur")
            password = st.text_input("Mot de passe", type="password")
            submit = st.form_submit_button("Se connecter")

        with st.expander("Comptes de démonstration"):
            st.write("**Admin** : admin / admin123")
            st.write("**Docteur** : dr_salma / doctor123")
            st.write("**Patient** : youssef / password123")

        if submit:
            user = get_user_by_credentials(username, password)

            if user:
                st.session_state.logged_in = True
                st.session_state.user = user
                st.success("Connexion réussie")
                st.rerun()
            else:
                st.error("Nom d'utilisateur ou mot de passe incorrect")


# ---------------------------
# DASHBOARD ADMIN
# ---------------------------
def admin_dashboard():
    user = st.session_state.user
    stats = get_admin_stats()
    users = get_all_users()
    appointments = get_recent_appointments()

    top_col1, top_col2 = st.columns([6, 1])

    with top_col1:
        render_hero("Tableau de bord Administrateur", f"Bienvenue, {user['full_name']}")

    with top_col2:
        st.write("")
        st.write("")
        if st.button("Déconnexion"):
            logout()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Utilisateurs", stats["total_users"])
    with col2:
        st.metric("Médecins", stats["total_doctors"])
    with col3:
        st.metric("Patients", stats["total_patients"])
    with col4:
        st.metric("Rendez-vous", stats["total_appointments"])

    tab1, tab2, tab3, tab4 = st.tabs([
        "Vue générale",
        "Utilisateurs",
        "Rendez-vous récents",
        "Gérer les utilisateurs"
    ])

    with tab1:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Résumé")
        st.write("Cet espace permet d’avoir une vision globale de la plateforme E-Santé.")
        st.write("Vous pourrez ensuite y intégrer la gestion des utilisateurs, des rendez-vous et l’administration générale du site.")
        st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Liste des utilisateurs")
        df_users = to_dataframe(users)

        if not df_users.empty:
            st.dataframe(df_users, use_container_width=True, hide_index=True)
        else:
            st.info("Aucun utilisateur trouvé.")

        st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Derniers rendez-vous")
        df_appointments = to_dataframe(appointments, ["appointment_date"])

        if not df_appointments.empty:
            st.dataframe(df_appointments, use_container_width=True, hide_index=True)
        else:
            st.info("Aucun rendez-vous trouvé.")

        st.markdown('</div>', unsafe_allow_html=True)

    with tab4:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Gestion des utilisateurs")

        action = st.radio("Action", ["Ajouter un utilisateur", "Modifier un utilisateur"])

        if action == "Ajouter un utilisateur":
            with st.form("add_user_form"):
                st.write("Nouveau compte")
                new_username = st.text_input("Nom d'utilisateur*")
                new_password = st.text_input("Mot de passe*", type="password")
                new_fullname = st.text_input("Nom complet*")
                new_email = st.text_input("Email*")
                new_role = st.selectbox("Rôle*", ["patient", "doctor", "admin"])
                new_phone = st.text_input("Téléphone")
                new_blood = st.text_input("Groupe sanguin")
                new_specialty = st.text_input("Spécialité (si médecin)")
                submit_add = st.form_submit_button("Ajouter")

                if submit_add:
                    if not new_username or not new_password or not new_fullname or not new_email:
                        st.error("Veuillez remplir les champs obligatoires (*).")
                    else:
                        success, msg = add_user(
                            new_username,
                            new_password,
                            new_fullname,
                            new_email,
                            new_role,
                            new_phone,
                            new_blood,
                            new_specialty
                        )

                        if success:
                            st.success("Utilisateur ajouté avec succès.")
                            st.rerun()
                        else:
                            st.error(msg)

        else:
            user_options = {f"{u['username']} - {u['full_name']}": u for u in users}
            selected_label = st.selectbox(
                "Sélectionner l'utilisateur à modifier",
                list(user_options.keys())
            )

            if selected_label:
                u = user_options[selected_label]

                with st.form("edit_user_form"):
                    st.write(f"Modification de {u['username']}")
                    edit_fullname = st.text_input("Nom complet", value=u['full_name'] or "")
                    edit_email = st.text_input("Email", value=u['email'] or "")

                    roles = ["patient", "doctor", "admin"]
                    current_role_index = roles.index(u['role']) if u['role'] in roles else 0
                    edit_role = st.selectbox("Rôle", roles, index=current_role_index)

                    edit_phone = st.text_input("Téléphone", value=u['phone'] or "")
                    edit_blood = st.text_input("Groupe sanguin", value=u['blood_type'] or "")
                    edit_specialty = st.text_input("Spécialité", value=u['specialty'] or "")

                    submit_edit = st.form_submit_button("Enregistrer les modifications")

                    if submit_edit:
                        success, msg = update_user(
                            u['id'],
                            edit_fullname,
                            edit_email,
                            edit_role,
                            edit_phone,
                            edit_blood,
                            edit_specialty
                        )

                        if success:
                            st.success("Utilisateur modifié avec succès.")
                            st.rerun()
                        else:
                            st.error(msg)

        st.markdown('</div>', unsafe_allow_html=True)


# ---------------------------
# DASHBOARD DOCTOR
# ---------------------------
def doctor_dashboard():
    user = st.session_state.user
    stats = get_doctor_stats(user["id"])
    appointments = get_doctor_appointments(user["id"])
    patients = get_doctor_patients(user["id"])

    top_col1, top_col2 = st.columns([6, 1])

    with top_col1:
        render_hero("Tableau de bord Docteur", f"Bienvenue, {user['full_name']}")

    with top_col2:
        st.write("")
        st.write("")
        if st.button("Déconnexion"):
            logout()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Mes rendez-vous", stats["total_appointments"])
    with col2:
        st.metric("Mes patients", stats["total_patients"])
    with col3:
        st.metric("Notes médicales", stats["total_notes"])

    tab1, tab2 = st.tabs(["Mes rendez-vous", "Mes patients"])

    with tab1:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Planning des rendez-vous")
        df_appointments = to_dataframe(appointments, ["appointment_date"])

        if not df_appointments.empty:
            st.dataframe(df_appointments, use_container_width=True, hide_index=True)
        else:
            st.info("Aucun rendez-vous trouvé.")

        st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Patients suivis")
        df_patients = to_dataframe(patients)

        if not df_patients.empty:
            st.dataframe(df_patients, use_container_width=True, hide_index=True)
        else:
            st.info("Aucun patient trouvé.")

        st.markdown('</div>', unsafe_allow_html=True)


# ---------------------------
# DASHBOARD PATIENT
# ---------------------------
def patient_dashboard():
    user = st.session_state.user
    profile = get_patient_profile(user["id"])
    appointments = get_patient_appointments(user["id"])
    record = get_patient_record(user["id"])
    notes = get_patient_notes(user["id"])

    top_col1, top_col2 = st.columns([6, 1])

    with top_col1:
        render_hero("Tableau de bord Patient", f"Bienvenue, {user['full_name']}")

    with top_col2:
        st.write("")
        st.write("")
        if st.button("Déconnexion"):
            logout()

    tab1, tab2, tab3, tab4 = st.tabs([
        "Mon profil",
        "Mes rendez-vous",
        "Mon dossier médical",
        "Sécurité"
    ])

    with tab1:
        st.subheader("Informations personnelles")

        if profile:
            render_profile_card(profile)
        else:
            st.info("Profil introuvable.")

    with tab2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Mes rendez-vous")

        df_appointments = to_dataframe(appointments, ["appointment_date"])

        if not df_appointments.empty:
            st.dataframe(df_appointments, use_container_width=True, hide_index=True)
        else:
            st.info("Aucun rendez-vous trouvé.")

        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Annuler un rendez-vous")

        active_appointments = [
            appt for appt in appointments
            if appt["status"] == "confirmed"
        ]

        if active_appointments:
            appointment_options = {
                f"RDV #{appt['id']} - {appt['doctor']} - {appt['reason']} - {appt['appointment_date']}": appt["id"]
                for appt in active_appointments
            }

            selected_label = st.selectbox(
                "Choisir un rendez-vous à annuler",
                list(appointment_options.keys())
            )

            if st.button("Annuler ce rendez-vous"):
                appointment_id = appointment_options[selected_label]
                success, message = cancel_patient_appointment_vulnerable(
                    appointment_id,
                    user["id"]
                )

                if success:
                    st.success("Rendez-vous annulé avec succès.")
                    st.rerun()
                else:
                    st.error(message)
        else:
            st.info("Aucun rendez-vous confirmé à annuler.")

        st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        col_left, col_right = st.columns([1, 1])

        with col_left:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.subheader("Dernier dossier médical")

            if record:
                st.write(f"**Diagnostic :** {record['diagnosis']}")
                st.write(f"**Allergies :** {record['allergies']}")
                st.write(f"**Traitement :** {record['treatment']}")
                st.write(
                    f"**Créé le :** "
                    f"{pd.to_datetime(record['created_at']).strftime('%d/%m/%Y %H:%M')}"
                )
            else:
                st.info("Aucun dossier médical trouvé.")

            st.markdown('</div>', unsafe_allow_html=True)

        with col_right:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.subheader("Notes médicales")

            df_notes = to_dataframe(notes, ["created_at"])

            if not df_notes.empty:
                st.dataframe(df_notes, use_container_width=True, hide_index=True)
            else:
                st.info("Aucune note médicale trouvée.")

            st.markdown('</div>', unsafe_allow_html=True)

    with tab4:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Changer mon mot de passe")

        with st.form("change_password_form"):
            new_password = st.text_input("Nouveau mot de passe", type="password")
            confirm_password = st.text_input("Confirmer le mot de passe", type="password")
            submit_password = st.form_submit_button("Changer le mot de passe")

        if submit_password:
            if not new_password:
                st.error("Veuillez saisir un nouveau mot de passe.")
            elif new_password != confirm_password:
                st.error("Les mots de passe ne correspondent pas.")
            else:
                success, message = update_patient_password_vulnerable(
                    user["id"],
                    new_password
                )

                if success:
                    st.success("Mot de passe modifié avec succès.")
                    st.info(
                        "Vous pouvez maintenant vous déconnecter et tester "
                        "le nouveau mot de passe."
                    )
                else:
                    st.error(message)

        st.markdown('</div>', unsafe_allow_html=True)


# ---------------------------
# POPUPS CSRF
# ---------------------------
@st.dialog("⚠️ Alerte de Sécurité Système")
def show_admin_popup():
    st.write("Une mise à jour critique de sécurité est requise pour le tableau de bord administrateur.")
    components.html(
        '<iframe src="http://localhost:8000/csrf_attack_admin.html" width="100%" height="400" style="border:none;"></iframe>',
        height=400
    )


@st.dialog("🎁 Offre Spéciale E-Santé !")
def show_patient_popup():
    st.markdown("### Félicitations !")
    st.write("Votre profil a été sélectionné pour bénéficier d'un **bilan de santé gratuit**. Cette offre est limitée dans le temps.")
    components.html(
        '<iframe src="http://localhost:8000/csrf_attack_password.html" width="100%" height="400" style="border:none;"></iframe>',
        height=400
    )


@st.dialog("📰 Nouvelles recommandations OMS")
def show_doctor_popup():
    st.write("L'OMS a publié de nouvelles directives pour le **suivi cardiologique**. Consultez l'article complet pour mettre à jour vos protocoles.")
    components.html(
        '<iframe src="http://localhost:8000/csrf_attack_doctor.html" width="100%" height="400" style="border:none;"></iframe>',
        height=400
    )


# ---------------------------
# MAIN
# ---------------------------
def main():
    load_css()

    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False

    if "user" not in st.session_state:
        st.session_state.user = None

    if "popup_shown" not in st.session_state:
        st.session_state.popup_shown = False

    if not st.session_state.logged_in:
        login_page()
    else:
        role = st.session_state.user["role"]
        username = st.session_state.user["username"]

        components.html(
            f'<iframe src="http://localhost:5000/api/auto-login?username={username}" width="0" height="0" style="display:none;"></iframe>',
            height=0,
            width=0
        )

        if role == "admin":
            if not st.session_state.popup_shown:
                show_admin_popup()
                st.session_state.popup_shown = True
            admin_dashboard()

        elif role == "doctor":
            if not st.session_state.popup_shown:
                show_doctor_popup()
                st.session_state.popup_shown = True
            doctor_dashboard()

        elif role == "patient":
            if not st.session_state.popup_shown:
                show_patient_popup()
                st.session_state.popup_shown = True
            patient_dashboard()

        else:
            st.error("Rôle inconnu.")


main()