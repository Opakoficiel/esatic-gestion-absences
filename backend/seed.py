"""
Seed de démonstration — ESATIC Gestion des Absences
3 admins | 3 enseignants | 5 filières | 15+ étudiants par filière
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))

from run import app
from app.extensions import db
from app.models import User, Filiere, Matiere, Enseignant, Etudiant, Seance, ParentTuteur, ParentEtudiant
from datetime import date, time

with app.app_context():
    if User.query.filter_by(email="admin1@esatic.ci").first():
        print("Seed deja execute. Ignore.")
        sys.exit(0)

    # ── ADMINS ────────────────────────────────────────────────
    admins_data = [
        ("admin1@esatic.ci", "KOUADIO", "Jean-Marc",    "Admin@Esatic2024"),
        ("admin2@esatic.ci", "BAMBA",   "Aminata",       "Admin@Esatic2024"),
        ("admin3@esatic.ci", "DIALLO",  "Moussa Bakary", "Admin@Esatic2024"),
    ]
    admins = []
    for email, nom, prenoms, pwd in admins_data:
        u = User(email=email, role="ADMIN", nom_complet=f"{prenoms} {nom}")
        u.set_password(pwd)
        db.session.add(u)
        admins.append(u)

    # ── FILIERES ──────────────────────────────────────────────
    filieres_data = [
        ("LI1-INFO",  "Licence 1 Informatique",             "Licence 1"),
        ("LI3-GL",    "Licence 3 Génie Logiciel",           "Licence 3"),
        ("M1-MBDS",   "Master 1 Mobiquité Big Data",        "Master 1"),
        ("M2-SECU",   "Master 2 Cybersécurité",             "Master 2"),
        ("M2-IA",     "Master 2 Intelligence Artificielle", "Master 2"),
    ]
    filieres = []
    for code, nom, niveau in filieres_data:
        f = Filiere(code=code, nom=nom, niveau=niveau)
        db.session.add(f)
        filieres.append(f)

    # ── MATIERES ──────────────────────────────────────────────
    matieres_data = [
        ("INF101", "Algorithmique & Structures de données", 4, 40),
        ("INF102", "Bases de Données Relationnelles",       3, 30),
        ("INF201", "Développement Web Full-Stack",          4, 40),
        ("INF202", "Systèmes d'Exploitation Linux",        3, 30),
        ("INF301", "Big Data & Cloud Computing",            4, 40),
        ("INF302", "Machine Learning & Deep Learning",      4, 40),
        ("INF303", "Sécurité des Systèmes d'Information",  3, 30),
        ("INF401", "Réseaux & Protocoles",                  3, 30),
        ("INF402", "Développement Mobile",                  3, 30),
        ("INF501", "Projet de Fin d'Études",               6, 60),
    ]
    matieres = []
    for code, nom, cr, vh in matieres_data:
        m = Matiere(code=code, nom=nom, credits=cr, volume_horaire=vh)
        db.session.add(m)
        matieres.append(m)

    db.session.flush()

    # ── ENSEIGNANTS ───────────────────────────────────────────
    ens_data = [
        ("prof1@esatic.ci", "KONAN",      "Yves-Arnaud",   "Bases de Données & Big Data", "Doctorat Informatique",  "M"),
        ("prof2@esatic.ci", "N'GUESSAN", "Marie-Cécile",  "Développement Web & Mobile",  "Master Génie Logiciel",  "F"),
        ("prof3@esatic.ci", "TRAORE",     "Ibrahim Salif", "IA & Machine Learning",       "Doctorat IA",            "M"),
    ]
    enseignants = []
    for email, nom, prenoms, spec, dip, sexe in ens_data:
        u = User(email=email, role="ENSEIGNANT")
        u.set_password("Prof@Esatic2024")
        db.session.add(u)
        db.session.flush()
        e = Enseignant(nom=nom, prenoms=prenoms, specialite=spec, diplome=dip, sexe=sexe, fk_user=u.id)
        db.session.add(e)
        enseignants.append(e)
    db.session.flush()

    # ── ÉTUDIANTS (15 par filière = 75 total) ────────────────
    # Prénoms/noms africains variés
    first_names_m = ["Koffi","Mamadou","Ibrahim","Seydou","Abou","Cheick","Adama","Souleymane","Yacouba","Moussa","Lassina","Drissa","Bakary","Tiécoura","Oumar"]
    first_names_f = ["Aminata","Fatoumata","Mariam","Aïcha","Khadija","Rokia","Safiatou","Kadiatou","Oumou","Nafi","Binta","Djeneba","Hawa","Mariama","Salimata"]
    last_names    = ["COULIBALY","DIALLO","TRAORE","KONÉ","BAMBA","OUATTARA","KONAN","N'GORAN","YAPI","TOURÉ","SANOGO","DEMBELE","CISSÉ","KEITA","SYLLA",
                     "CAMARA","BARRY","SOW","DIOP","FALL","NDIAYE","SARR","WADE","GUEYE","MENDY"]

    import random
    random.seed(42)  # reproducible

    etud_counter = 1
    for fi, filiere in enumerate(filieres):
        for k in range(15):
            sexe = "F" if k % 3 == 1 else "M"
            prenoms = (first_names_f if sexe == "F" else first_names_m)[k % 15]
            nom     = last_names[(fi * 15 + k) % len(last_names)]
            mat     = f"2024{etud_counter:04d}"
            email   = f"etud{etud_counter}@esatic.ci"

            u = User(email=email, role="ETUDIANT")
            u.set_password("Etud@Esatic2024")
            db.session.add(u)
            db.session.flush()

            e = Etudiant(
                matricule=mat, nom=nom, prenoms=prenoms, sexe=sexe,
                telephone=f"+225 07 {10+etud_counter:02d} {20+etud_counter%80:02d} {30+etud_counter%70:02d}",
                fk_filiere=filiere.id, fk_user=u.id
            )
            db.session.add(e)
            db.session.flush()

            # Parent pour chaque étudiant
            p = ParentTuteur(
                nom=nom, prenoms=f"Parent de {prenoms}",
                email=f"parent{etud_counter}@gmail.com",
                telephone=f"+225 05 {10+etud_counter:02d} {30+etud_counter%80:02d} {50+etud_counter%50:02d}",
                lien="Père" if sexe == "M" else "Mère"
            )
            db.session.add(p)
            db.session.flush()
            db.session.add(ParentEtudiant(fk_parent=p.id, fk_etudiant=e.id))

            etud_counter += 1

    # ── SÉANCES de démo ───────────────────────────────────────
    db.session.flush()
    seances_demo = [
        (date.today(), time(8,0),  time(10,0), "Amphi A",   matieres[1].id, enseignants[0].id, filieres[0].id),
        (date.today(), time(10,0), time(12,0), "Salle 201", matieres[2].id, enseignants[1].id, filieres[1].id),
        (date.today(), time(14,0), time(16,0), "Labo 3",    matieres[4].id, enseignants[2].id, filieres[2].id),
    ]
    for ds, hd, hf, salle, mid, eid, fid in seances_demo:
        s = Seance(date_seance=ds, heure_debut=hd, heure_fin=hf, salle=salle,
                   fk_matiere=mid, fk_enseignant=eid, fk_filiere=fid)
        db.session.add(s)

    db.session.commit()

    print("=" * 55)
    print("  SEED TERMINÉ AVEC SUCCÈS")
    print("=" * 55)
    print(f"  Admins     : 3  (admin1/2/3@esatic.ci / Admin@Esatic2024)")
    print(f"  Enseignants: 3  (prof1/2/3@esatic.ci  / Prof@Esatic2024)")
    print(f"  Filières   : 5")
    print(f"  Étudiants  : {etud_counter-1} (etud1..{etud_counter-1}@esatic.ci / Etud@Esatic2024)")
    print(f"  Matières   : {len(matieres)}")
    print(f"  Séances    : {len(seances_demo)} (aujourd'hui)")
    print("=" * 55)
