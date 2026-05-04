"""
Admin API — full validation, mandatory parent on student registration,
CSV/PDF export endpoints.
"""
import io, csv
from datetime import datetime
from functools import wraps

from flask import request, send_file, current_app
from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt

from ...extensions import db
from ...models import (User, Filiere, Etudiant, ParentTuteur, ParentEtudiant,
                        Enseignant, Matiere, Seance, PresenceAbsence)
from ...schemas import (FiliereSchema, EtudiantSchema, EnseignantSchema,
                         MatiereSchema, SeanceSchema, PresenceAbsenceSchema,
                         ParentTuteurSchema)
from ...utils.notifications import notify_justification_result
from ...utils.validators import (validate_email, validate_name, validate_phone,
                                  validate_matricule, validate_code,
                                  validate_required, collect_errors)
from . import api

# ── Auth decorator ─────────────────────────────────────────────
def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        if get_jwt().get("role") != "ADMIN":
            return {"message": "Accès réservé aux administrateurs."}, 403
        return fn(*args, **kwargs)
    return wrapper

# ── Schemas ────────────────────────────────────────────────────
filiere_schema    = FiliereSchema()
filieres_schema   = FiliereSchema(many=True)
etudiant_schema   = EtudiantSchema()
etudiants_schema  = EtudiantSchema(many=True)
enseignant_schema  = EnseignantSchema()
enseignants_schema = EnseignantSchema(many=True)
matiere_schema    = MatiereSchema()
matieres_schema   = MatiereSchema(many=True)
seance_schema     = SeanceSchema()
seances_schema    = SeanceSchema(many=True)
presence_schema   = PresenceAbsenceSchema()
presences_schema  = PresenceAbsenceSchema(many=True)
parent_schema     = ParentTuteurSchema()
parents_schema    = ParentTuteurSchema(many=True)


# ════════ FILIERES ════════════════════════════════════════════
class FiliereListResource(Resource):
    @jwt_required()
    def get(self):
        return filieres_schema.dump(Filiere.query.order_by(Filiere.nom).all()), 200

    @admin_required
    def post(self):
        d = request.get_json() or {}
        errs = collect_errors(
            validate_code(d.get("code"), "code", "Le code"),
            validate_name(d.get("nom"), "nom", "Le nom"),
        )
        if errs:
            return {"errors": errs}, 422
        code = d["code"].strip().upper()
        if Filiere.query.filter_by(code=code).first():
            return {"message": "Code filière déjà existant."}, 409
        f = Filiere(code=code, nom=d["nom"].strip(),
                    niveau=(d.get("niveau") or "").strip() or None)
        db.session.add(f); db.session.commit()
        return filiere_schema.dump(f), 201

class FiliereResource(Resource):
    @jwt_required()
    def get(self, fid):
        return filiere_schema.dump(Filiere.query.get_or_404(fid)), 200

    @admin_required
    def put(self, fid):
        f = Filiere.query.get_or_404(fid)
        d = request.get_json() or {}
        if "code" in d:
            e = validate_code(d["code"], "code", "Le code")
            if e: return {"errors": e}, 422
            f.code = d["code"].strip().upper()
        if "nom" in d:
            e = validate_name(d["nom"], "nom", "Le nom")
            if e: return {"errors": e}, 422
            f.nom = d["nom"].strip()
        if "niveau" in d:
            f.niveau = (d["niveau"] or "").strip() or None
        db.session.commit()
        return filiere_schema.dump(f), 200

    @admin_required
    def delete(self, fid):
        f = Filiere.query.get_or_404(fid)
        db.session.delete(f); db.session.commit()
        return {"message": "Filière supprimée."}, 200


# ════════ MATIERES ════════════════════════════════════════════
class MatiereListResource(Resource):
    @jwt_required()
    def get(self):
        return matieres_schema.dump(Matiere.query.order_by(Matiere.nom).all()), 200

    @admin_required
    def post(self):
        d = request.get_json() or {}
        errs = collect_errors(
            validate_code(d.get("code"), "code", "Le code"),
            validate_name(d.get("nom"), "nom", "Le nom"),
        )
        if errs: return {"errors": errs}, 422
        code = d["code"].strip().upper()
        if Matiere.query.filter_by(code=code).first():
            return {"message": "Code matière déjà existant."}, 409
        m = Matiere(code=code, nom=d["nom"].strip(),
                    credits=int(d.get("credits") or 0),
                    volume_horaire=int(d.get("volume_horaire") or 0))
        db.session.add(m); db.session.commit()
        return matiere_schema.dump(m), 201

class MatiereResource(Resource):
    @jwt_required()
    def get(self, mid): return matiere_schema.dump(Matiere.query.get_or_404(mid)), 200

    @admin_required
    def put(self, mid):
        m = Matiere.query.get_or_404(mid)
        d = request.get_json() or {}
        if "nom" in d:
            e = validate_name(d["nom"], "nom", "Le nom")
            if e: return {"errors": e}, 422
            m.nom = d["nom"].strip()
        if "code" in d:
            e = validate_code(d["code"], "code", "Le code")
            if e: return {"errors": e}, 422
            m.code = d["code"].strip().upper()
        m.credits        = int(d.get("credits") or m.credits)
        m.volume_horaire = int(d.get("volume_horaire") or m.volume_horaire)
        db.session.commit()
        return matiere_schema.dump(m), 200

    @admin_required
    def delete(self, mid):
        m = Matiere.query.get_or_404(mid)
        db.session.delete(m); db.session.commit()
        return {"message": "Matière supprimée."}, 200


# ════════ ENSEIGNANTS ═════════════════════════════════════════
class EnseignantListResource(Resource):
    @jwt_required()
    def get(self):
        return enseignants_schema.dump(Enseignant.query.order_by(Enseignant.nom).all()), 200

    @admin_required
    def post(self):
        d = request.get_json() or {}
        errs = collect_errors(
            validate_email(d.get("email")),
            validate_name(d.get("nom"),     "nom",     "Le nom"),
            validate_name(d.get("prenoms"), "prenoms", "Les prénoms") if d.get("prenoms") else None,
            validate_phone(d.get("telephone"), "telephone"),
        )
        if errs: return {"errors": errs}, 422
        if User.query.filter_by(email=d["email"].strip().lower()).first():
            return {"message": "Cet e-mail est déjà utilisé."}, 409
        user = User(email=d["email"].strip().lower(), role="ENSEIGNANT")
        user.set_password(d.get("password") or "Esatic@2024")
        db.session.add(user); db.session.flush()
        ens = Enseignant(
            nom=d["nom"].strip().upper(),
            prenoms=(d.get("prenoms") or "").strip().title() or None,
            specialite=(d.get("specialite") or "").strip() or None,
            diplome=(d.get("diplome") or "").strip() or None,
            sexe=d.get("sexe") or None,
            telephone=(d.get("telephone") or "").strip() or None,
            fk_user=user.id
        )
        db.session.add(ens); db.session.commit()
        return enseignant_schema.dump(ens), 201

class EnseignantResource(Resource):
    @jwt_required()
    def get(self, eid): return enseignant_schema.dump(Enseignant.query.get_or_404(eid)), 200

    @admin_required
    def put(self, eid):
        ens = Enseignant.query.get_or_404(eid)
        d   = request.get_json() or {}
        if "nom" in d:
            e = validate_name(d["nom"], "nom", "Le nom")
            if e: return {"errors": e}, 422
            ens.nom = d["nom"].strip().upper()
        if "prenoms" in d and d["prenoms"]:
            e = validate_name(d["prenoms"], "prenoms", "Les prénoms")
            if e: return {"errors": e}, 422
            ens.prenoms = d["prenoms"].strip().title()
        if "telephone" in d:
            e = validate_phone(d["telephone"], "telephone")
            if e: return {"errors": e}, 422
            ens.telephone = d["telephone"].strip() or None
        if "email" in d and ens.user:
            e = validate_email(d["email"])
            if e: return {"errors": e}, 422
            ens.user.email = d["email"].strip().lower()
        ens.specialite = (d.get("specialite") or ens.specialite)
        ens.diplome    = (d.get("diplome")    or ens.diplome)
        ens.sexe       = (d.get("sexe")       or ens.sexe)
        db.session.commit()
        return enseignant_schema.dump(ens), 200

    @admin_required
    def delete(self, eid):
        ens = Enseignant.query.get_or_404(eid)
        if ens.user: db.session.delete(ens.user)
        db.session.delete(ens); db.session.commit()
        return {"message": "Enseignant supprimé."}, 200


# ════════ ÉTUDIANTS ═══════════════════════════════════════════
class EtudiantListResource(Resource):
    @jwt_required()
    def get(self):
        fid = request.args.get("filiere_id", type=int)
        q   = Etudiant.query.order_by(Etudiant.nom)
        if fid: q = q.filter_by(fk_filiere=fid)
        return etudiants_schema.dump(q.all()), 200

    @admin_required
    def post(self):
        d = request.get_json() or {}
        # Student fields
        errs = collect_errors(
            validate_matricule(d.get("matricule")),
            validate_name(d.get("nom"),     "nom",     "Le nom"),
            validate_name(d.get("prenoms"), "prenoms", "Les prénoms"),
            validate_email(d.get("email")),
            validate_required(d.get("fk_filiere"), "fk_filiere", "La filière"),
            validate_phone(d.get("telephone"), "telephone"),
            # Parent obligatoire
            validate_name(d.get("parent_nom"),   "parent_nom",   "Le nom du parent"),
            validate_email(d.get("parent_email")),
            validate_phone(d.get("parent_telephone"), "parent_telephone", required=True),
        )
        if errs: return {"errors": errs}, 422

        mat = d["matricule"].strip().upper()
        if Etudiant.query.filter_by(matricule=mat).first():
            return {"message": "Ce matricule existe déjà."}, 409
        if User.query.filter_by(email=d["email"].strip().lower()).first():
            return {"message": "Cet e-mail étudiant est déjà utilisé."}, 409

        user = User(email=d["email"].strip().lower(), role="ETUDIANT")
        user.set_password(d.get("password") or "Esatic@2024")
        db.session.add(user); db.session.flush()

        etud = Etudiant(
            matricule=mat,
            nom=d["nom"].strip().upper(),
            prenoms=d["prenoms"].strip().title(),
            sexe=d.get("sexe") or None,
            telephone=(d.get("telephone") or "").strip() or None,
            fk_filiere=int(d["fk_filiere"]),
            fk_user=user.id
        )
        db.session.add(etud); db.session.flush()

        # Create parent record
        p = ParentTuteur(
            nom=d["parent_nom"].strip().upper(),
            prenoms=(d.get("parent_prenoms") or "").strip().title() or None,
            email=d.get("parent_email", "").strip().lower() or None,
            telephone=d["parent_telephone"].strip(),
            lien=(d.get("parent_lien") or "Tuteur").strip()
        )
        db.session.add(p); db.session.flush()
        db.session.add(ParentEtudiant(fk_parent=p.id, fk_etudiant=etud.id))
        db.session.commit()
        return etudiant_schema.dump(etud), 201

class EtudiantResource(Resource):
    @jwt_required()
    def get(self, eid): return etudiant_schema.dump(Etudiant.query.get_or_404(eid)), 200

    @admin_required
    def put(self, eid):
        etud = Etudiant.query.get_or_404(eid)
        d    = request.get_json() or {}
        if "nom" in d:
            e = validate_name(d["nom"], "nom", "Le nom")
            if e: return {"errors": e}, 422
            etud.nom = d["nom"].strip().upper()
        if "prenoms" in d:
            e = validate_name(d["prenoms"], "prenoms", "Les prénoms")
            if e: return {"errors": e}, 422
            etud.prenoms = d["prenoms"].strip().title()
        if "telephone" in d:
            e = validate_phone(d["telephone"], "telephone")
            if e: return {"errors": e}, 422
            etud.telephone = d["telephone"].strip() or None
        if "fk_filiere" in d:
            etud.fk_filiere = int(d["fk_filiere"])
        if "sexe" in d:
            etud.sexe = d["sexe"] or None
        if "email" in d and etud.user:
            e = validate_email(d["email"])
            if e: return {"errors": e}, 422
            etud.user.email = d["email"].strip().lower()
        db.session.commit()
        return etudiant_schema.dump(etud), 200

    @admin_required
    def delete(self, eid):
        etud = Etudiant.query.get_or_404(eid)
        if etud.user: db.session.delete(etud.user)
        db.session.delete(etud); db.session.commit()
        return {"message": "Étudiant supprimé."}, 200


# ════════ PARENTS ═════════════════════════════════════════════
class EtudiantParentsResource(Resource):
    @jwt_required()
    def get(self, eid):
        etud = Etudiant.query.get_or_404(eid)
        return parents_schema.dump([pe.parent for pe in etud.parents.all()]), 200

    @admin_required
    def post(self, eid):
        etud = Etudiant.query.get_or_404(eid)
        d    = request.get_json() or {}
        errs = collect_errors(
            validate_name(d.get("nom"), "nom", "Le nom du parent"),
            validate_phone(d.get("telephone"), "telephone", required=True),
            validate_email(d.get("email")) if d.get("email") else None,
        )
        if errs: return {"errors": errs}, 422
        p = ParentTuteur(
            nom=d["nom"].strip().upper(),
            prenoms=(d.get("prenoms") or "").strip().title() or None,
            email=(d.get("email") or "").strip().lower() or None,
            telephone=d["telephone"].strip(),
            lien=(d.get("lien") or "Tuteur").strip()
        )
        db.session.add(p); db.session.flush()
        db.session.add(ParentEtudiant(fk_parent=p.id, fk_etudiant=etud.id))
        db.session.commit()
        return parent_schema.dump(p), 201


# ════════ SÉANCES ═════════════════════════════════════════════
class SeanceListResource(Resource):
    @jwt_required()
    def get(self):
        fid = request.args.get("filiere_id", type=int)
        eid = request.args.get("enseignant_id", type=int)
        date_str = request.args.get("date")
        q = Seance.query.order_by(Seance.date_seance.desc(), Seance.heure_debut)
        if fid: q = q.filter_by(fk_filiere=fid)
        if eid: q = q.filter_by(fk_enseignant=eid)
        if date_str:
            try:
                q = q.filter_by(date_seance=datetime.strptime(date_str, "%Y-%m-%d").date())
            except ValueError:
                pass
        return seances_schema.dump(q.all()), 200

    @admin_required
    def post(self):
        d = request.get_json() or {}
        errs = collect_errors(
            validate_required(d.get("date_seance"),   "date_seance",   "La date"),
            validate_required(d.get("heure_debut"),   "heure_debut",   "L'heure de début"),
            validate_required(d.get("heure_fin"),     "heure_fin",     "L'heure de fin"),
            validate_required(d.get("fk_matiere"),    "fk_matiere",    "La matière"),
            validate_required(d.get("fk_enseignant"), "fk_enseignant", "L'enseignant"),
            validate_required(d.get("fk_filiere"),    "fk_filiere",    "La filière"),
        )
        if errs: return {"errors": errs}, 422
        try:
            hd = datetime.strptime(d["heure_debut"], "%H:%M").time()
            hf = datetime.strptime(d["heure_fin"],   "%H:%M").time()
            ds = datetime.strptime(d["date_seance"], "%Y-%m-%d").date()
        except ValueError as ex:
            return {"message": f"Format de date/heure invalide: {ex}"}, 422
        if hd >= hf:
            return {"errors": {"heure_fin": ["L'heure de fin doit être après l'heure de début."]}}, 422
        s = Seance(date_seance=ds, heure_debut=hd, heure_fin=hf,
                   salle=(d.get("salle") or "").strip() or None,
                   fk_matiere=int(d["fk_matiere"]),
                   fk_enseignant=int(d["fk_enseignant"]),
                   fk_filiere=int(d["fk_filiere"]))
        db.session.add(s); db.session.commit()
        return seance_schema.dump(s), 201

class SeanceResource(Resource):
    @jwt_required()
    def get(self, sid): return seance_schema.dump(Seance.query.get_or_404(sid)), 200

    @admin_required
    def put(self, sid):
        s = Seance.query.get_or_404(sid)
        d = request.get_json() or {}
        if "date_seance" in d:
            try: s.date_seance = datetime.strptime(d["date_seance"], "%Y-%m-%d").date()
            except ValueError: return {"errors": {"date_seance": ["Format invalide (YYYY-MM-DD)."]}}, 422
        if "heure_debut" in d:
            try: s.heure_debut = datetime.strptime(d["heure_debut"], "%H:%M").time()
            except ValueError: return {"errors": {"heure_debut": ["Format invalide (HH:MM)."]}}, 422
        if "heure_fin" in d:
            try: s.heure_fin = datetime.strptime(d["heure_fin"], "%H:%M").time()
            except ValueError: return {"errors": {"heure_fin": ["Format invalide (HH:MM)."]}}, 422
        s.salle         = (d.get("salle") or s.salle)
        s.fk_matiere    = int(d.get("fk_matiere")    or s.fk_matiere)
        s.fk_enseignant = int(d.get("fk_enseignant") or s.fk_enseignant)
        s.fk_filiere    = int(d.get("fk_filiere")    or s.fk_filiere)
        db.session.commit()
        return seance_schema.dump(s), 200

    @admin_required
    def delete(self, sid):
        s = Seance.query.get_or_404(sid)
        db.session.delete(s); db.session.commit()
        return {"message": "Séance supprimée."}, 200


# ════════ ABSENCES REPORT ═════════════════════════════════════
class AbsenceReportResource(Resource):
    @jwt_required()
    def get(self):
        fid      = request.args.get("filiere_id",  type=int)
        eid      = request.args.get("etudiant_id", type=int)
        mid      = request.args.get("matiere_id",  type=int)
        statut   = request.args.get("statut")
        statut_j = request.args.get("statut_justif")
        fmt      = request.args.get("format", "json")   # json | csv

        q = PresenceAbsence.query.join(Seance).order_by(Seance.date_seance.desc())
        if fid:      q = q.filter(Seance.fk_filiere   == fid)
        if eid:      q = q.filter(PresenceAbsence.fk_etudiant == eid)
        if mid:      q = q.filter(Seance.fk_matiere   == mid)
        if statut:   q = q.filter(PresenceAbsence.statut == statut.upper())
        if statut_j: q = q.filter(PresenceAbsence.statut_justif == statut_j.upper())

        rows = q.all()

        if fmt == "csv":
            return _export_csv(rows)

        if fmt == "pdf":
            buf, err = _export_pdf_absences(rows)
            if err:
                return {"message": f"PDF indisponible : {err}"}, 500
            fname = f"absences_esatic_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            return send_file(buf, mimetype="application/pdf",
                             as_attachment=True, download_name=fname)

        return presences_schema.dump(rows), 200




def _export_pdf_absences(rows, title="Rapport des Absences – ESATIC"):
    """Generate a PDF absence report using fpdf2."""
    try:
        from fpdf import FPDF
    except ImportError:
        return None, "fpdf2 not installed"

    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Header
    pdf.set_fill_color(0, 123, 189)
    pdf.rect(0, 0, 210, 28, 'F')
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(10, 8)
    pdf.cell(0, 12, "ESATIC – Ecole Superieure Africaine des TIC", ln=False)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_xy(10, 19)
    pdf.cell(0, 6, title)

    # Date
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(100, 100, 100)
    pdf.set_xy(10, 32)
    from datetime import datetime
    pdf.cell(0, 6, f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}")

    # Table header
    pdf.set_xy(10, 40)
    pdf.set_fill_color(232, 244, 251)
    pdf.set_text_color(0, 95, 145)
    pdf.set_font("Helvetica", "B", 8)
    cols = [("Matricule", 25), ("Nom", 35), ("Prénoms", 35), ("Filière", 40),
            ("Date", 22), ("Matière", 35), ("Statut", 18), ("Justif.", 20)]
    for label, w in cols:
        pdf.cell(w, 8, label, border="B", fill=True)
    pdf.ln()

    # Rows
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(30, 30, 30)
    for i, r in enumerate(rows):
        fill = i % 2 == 0
        pdf.set_fill_color(248, 251, 253) if fill else pdf.set_fill_color(255, 255, 255)
        row_data = [
            r.etudiant.matricule[:10] if r.etudiant else "",
            r.etudiant.nom[:14]       if r.etudiant else "",
            r.etudiant.prenoms[:14]   if r.etudiant else "",
            r.etudiant.filiere.nom[:18] if (r.etudiant and r.etudiant.filiere) else "",
            r.seance.date_seance.strftime("%d/%m/%Y") if r.seance else "",
            r.seance.matiere.nom[:18] if (r.seance and r.seance.matiere) else "",
            r.statut,
            r.statut_justif[:8],
        ]
        for val, (_, w) in zip(row_data, cols):
            pdf.cell(w, 6, str(val), border=0, fill=fill)
        pdf.ln()

    # Footer
    pdf.set_y(-15)
    pdf.set_font("Helvetica", "I", 7)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 5, f"ESATIC – {len(rows)} enregistrement(s)", align="C")

    import io
    try:
        pdf_bytes = bytes(pdf.output())
    except Exception:
        pdf_bytes = pdf.output(dest='S').encode('latin-1')
    buf = io.BytesIO(pdf_bytes)
    buf.seek(0)
    return buf, None

def _export_csv(rows):
    """Return a Flask response with a CSV file."""
    output = io.StringIO()
    writer = csv.writer(output, delimiter=';', quotechar='"',
                        quoting=csv.QUOTE_MINIMAL)
    writer.writerow([
        "Matricule", "Nom", "Prénoms", "Filière",
        "Date séance", "Matière", "Statut", "Justification", "Motif"
    ])
    for r in rows:
        writer.writerow([
            r.etudiant.matricule if r.etudiant else "",
            r.etudiant.nom       if r.etudiant else "",
            r.etudiant.prenoms   if r.etudiant else "",
            r.etudiant.filiere.nom if (r.etudiant and r.etudiant.filiere) else "",
            r.seance.date_seance.strftime("%d/%m/%Y") if r.seance else "",
            r.seance.matiere.nom if (r.seance and r.seance.matiere) else "",
            r.statut,
            r.statut_justif,
            r.motif_justification or "",
        ])
    output.seek(0)
    filename = f"absences_esatic_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return send_file(
        io.BytesIO(output.getvalue().encode("utf-8-sig")),
        mimetype="text/csv",
        as_attachment=True,
        download_name=filename
    )


# ════════ JUSTIFICATIONS (ADMIN) ══════════════════════════════
class JustifAdminResource(Resource):
    @admin_required
    def get(self):
        q = PresenceAbsence.query.filter_by(statut_justif="EN_ATTENTE").order_by(PresenceAbsence.soumis_le)
        return presences_schema.dump(q.all()), 200

class JustifAdminActionResource(Resource):
    @admin_required
    def put(self, pid):
        pa   = PresenceAbsence.query.get_or_404(pid)
        d    = request.get_json() or {}
        action = (d.get("action") or "").upper()
        if action not in ("VALIDE", "REFUSE"):
            return {"message": "Action invalide. Valeurs autorisées : VALIDE | REFUSE"}, 400
        pa.statut_justif     = action
        pa.traite_le         = datetime.utcnow()
        pa.commentaire_admin = (d.get("commentaire") or "").strip() or None
        if action == "VALIDE":
            pa.statut = "PRESENT"
        db.session.commit()
        notify_justification_result(pa.etudiant, pa, action == "VALIDE")
        return presence_schema.dump(pa), 200


# ════════ DASHBOARD STATS ════════════════════════════════════
class DashboardStatsResource(Resource):
    @admin_required
    def get(self):
        filieres = Filiere.query.all()
        taux = []
        for f in filieres:
            total = PresenceAbsence.query.join(Seance).filter(Seance.fk_filiere == f.id).count()
            abs_c = PresenceAbsence.query.filter_by(statut="ABSENT").join(Seance).filter(Seance.fk_filiere == f.id).count()
            taux.append({
                "filiere": f.nom, "total": total, "absences": abs_c,
                "taux": round(abs_c / total * 100, 1) if total else 0
            })
        return {
            "total_etudiants":   Etudiant.query.count(),
            "total_enseignants": Enseignant.query.count(),
            "total_seances":     Seance.query.count(),
            "total_absences":    PresenceAbsence.query.filter_by(statut="ABSENT").count(),
            "justif_en_attente": PresenceAbsence.query.filter_by(statut_justif="EN_ATTENTE").count(),
            "taux_par_filiere":  taux,
        }, 200


# ── Register routes ────────────────────────────────────────────
api.add_resource(FiliereListResource,       "/admin/filieres")
api.add_resource(FiliereResource,           "/admin/filieres/<int:fid>")
api.add_resource(MatiereListResource,       "/admin/matieres")
api.add_resource(MatiereResource,           "/admin/matieres/<int:mid>")
api.add_resource(EnseignantListResource,    "/admin/enseignants")
api.add_resource(EnseignantResource,        "/admin/enseignants/<int:eid>")
api.add_resource(EtudiantListResource,      "/admin/etudiants")
api.add_resource(EtudiantResource,          "/admin/etudiants/<int:eid>")
api.add_resource(EtudiantParentsResource,   "/admin/etudiants/<int:eid>/parents")
api.add_resource(SeanceListResource,        "/admin/seances")
api.add_resource(SeanceResource,            "/admin/seances/<int:sid>")
api.add_resource(AbsenceReportResource,     "/admin/absences")
api.add_resource(JustifAdminResource,       "/admin/justifications")
api.add_resource(JustifAdminActionResource, "/admin/justifications/<int:pid>")
api.add_resource(DashboardStatsResource,    "/admin/dashboard")
