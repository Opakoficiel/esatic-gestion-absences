"""
Enseignant API — appel with 30-min edit window, no RETARD, CSV/PDF export.
"""
import io, csv
from datetime import datetime
from functools import wraps

from flask import request, send_file
from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt, get_jwt_identity

from ...extensions import db
from ...models import Seance, Etudiant, PresenceAbsence, Enseignant, ParentEtudiant
from ...schemas import SeanceSchema, PresenceAbsenceSchema
from ...utils.notifications import send_absence_alert
from . import api

LOCK_MINUTES = 30

def ens_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        role = get_jwt().get("role")
        if role not in ("ENSEIGNANT", "ADMIN"):
            return {"message": "Accès réservé aux enseignants."}, 403
        return fn(*args, **kwargs)
    return wrapper

seance_schema    = SeanceSchema()
seances_schema   = SeanceSchema(many=True)
presence_schema  = PresenceAbsenceSchema()
presences_schema = PresenceAbsenceSchema(many=True)


def _get_ens(uid):
    return Enseignant.query.filter_by(fk_user=uid).first()


class EnseignantSeancesResource(Resource):
    @ens_required
    def get(self):
        uid = int(get_jwt_identity())
        role = get_jwt().get("role")
        q = Seance.query
        if role == "ENSEIGNANT":
            ens = _get_ens(uid)
            if not ens:
                return {"message": "Profil enseignant introuvable."}, 404
            q = q.filter_by(fk_enseignant=ens.id)
        date_str = request.args.get("date")
        if date_str:
            try:
                q = q.filter_by(date_seance=datetime.strptime(date_str, "%Y-%m-%d").date())
            except ValueError:
                pass
        seances = q.order_by(Seance.date_seance.desc(), Seance.heure_debut).all()
        result = seances_schema.dump(seances)
        # Enrich with timer info
        for s_dict, s_obj in zip(result, seances):
            s_dict["can_edit"]         = s_obj.can_edit
            s_dict["minutes_remaining"] = s_obj.minutes_remaining
            s_dict["minutes_since"]     = s_obj.minutes_since_submission
        return result, 200


class AppelSeanceResource(Resource):
    @ens_required
    def get(self, sid):
        """Return student list with their current status for a seance."""
        uid  = int(get_jwt_identity())
        role = get_jwt().get("role")
        seance = Seance.query.get_or_404(sid)

        # Ownership check for enseignant role
        if role == "ENSEIGNANT":
            ens = _get_ens(uid)
            if not ens or seance.fk_enseignant != ens.id:
                return {"message": "Cette séance ne vous appartient pas."}, 403

        etudiants = (Etudiant.query
                     .filter_by(fk_filiere=seance.fk_filiere)
                     .order_by(Etudiant.nom).all())
        students = []
        for e in etudiants:
            pa = PresenceAbsence.query.filter_by(
                fk_seance=sid, fk_etudiant=e.id).first()
            students.append({
                "etudiant_id": e.id, "matricule": e.matricule,
                "nom": e.nom, "prenoms": e.prenoms,
                "statut": pa.statut if pa else None, "pa_id": pa.id if pa else None,
            })
        return {
            "seance":            seance_schema.dump(seance),
            "appel_verrouille":  seance.appel_verrouille,
            "can_edit":          seance.can_edit,
            "minutes_remaining": seance.minutes_remaining,
            "etudiants":         students,
        }, 200

    @ens_required
    def post(self, sid):
        """Submit the full attendance list. Only ABSENT or PRESENT accepted."""
        uid  = int(get_jwt_identity())
        role = get_jwt().get("role")
        seance = Seance.query.get_or_404(sid)

        if role == "ENSEIGNANT":
            ens = _get_ens(uid)
            if not ens or seance.fk_enseignant != ens.id:
                return {"message": "Cette séance ne vous appartient pas."}, 403

        # Hard lock
        if seance.appel_verrouille:
            return {"message": "L'appel est définitivement verrouillé."}, 400

        data = request.get_json() or []
        absents = []
        for item in data:
            raw_statut = (item.get("statut") or "PRESENT").upper()
            if raw_statut not in ("PRESENT", "ABSENT"):
                return {
                    "message": f"Statut invalide '{raw_statut}'. Valeurs acceptées : PRESENT | ABSENT"
                }, 422
            pa = PresenceAbsence.query.filter_by(
                fk_seance=sid, fk_etudiant=item["etudiant_id"]).first()
            if pa:
                pa.statut = raw_statut
            else:
                pa = PresenceAbsence(
                    fk_seance=sid,
                    fk_etudiant=item["etudiant_id"],
                    statut=raw_statut
                )
                db.session.add(pa)
            if raw_statut == "ABSENT":
                absents.append(item["etudiant_id"])

        # Start the 30-min editable window
        seance.appel_soumis_le = datetime.utcnow()
        db.session.commit()

        # Send absence notifications
        for eid in absents:
            etud = Etudiant.query.get(eid)
            if etud:
                parents = [pe.parent for pe in etud.parents.all()]
                send_absence_alert(etud, seance, parents)

        return {
            "message":  "Appel enregistré. Vous pouvez le modifier pendant 30 minutes.",
            "absents":  len(absents),
            "can_edit": True,
            "minutes_remaining": LOCK_MINUTES,
        }, 200


class AppelSingleUpdateResource(Resource):
    """Update one student's status — only within the 30-min window."""
    @ens_required
    def put(self, sid, eid):
        uid  = int(get_jwt_identity())
        role = get_jwt().get("role")
        seance = Seance.query.get_or_404(sid)

        if role == "ENSEIGNANT":
            ens = _get_ens(uid)
            if not ens or seance.fk_enseignant != ens.id:
                return {"message": "Cette séance ne vous appartient pas."}, 403

        # Check hard lock
        if seance.appel_verrouille:
            return {"message": "L'appel est définitivement verrouillé."}, 400

        # Check 30-min window
        if not seance.can_edit:
            return {
                "message": "La fenêtre de modification de 30 minutes est expirée.",
                "can_edit": False
            }, 403

        d      = request.get_json() or {}
        statut = (d.get("statut") or "PRESENT").upper()
        if statut not in ("PRESENT", "ABSENT"):
            return {"message": "Statut invalide. Valeurs acceptées : PRESENT | ABSENT"}, 422

        pa = PresenceAbsence.query.filter_by(fk_seance=sid, fk_etudiant=eid).first()
        if pa:
            old_statut = pa.statut
            pa.statut  = statut
        else:
            pa = PresenceAbsence(fk_seance=sid, fk_etudiant=eid, statut=statut)
            db.session.add(pa)
            old_statut = None
        db.session.commit()

        # If newly absent, send notification
        if statut == "ABSENT" and old_statut != "ABSENT":
            etud = Etudiant.query.get(eid)
            if etud:
                parents = [pe.parent for pe in etud.parents.all()]
                send_absence_alert(etud, seance, parents)

        return {
            **presence_schema.dump(pa),
            "can_edit":          seance.can_edit,
            "minutes_remaining": seance.minutes_remaining,
        }, 200


class AppelLockResource(Resource):
    """Manually lock an appel before the 30-min window expires."""
    @ens_required
    def post(self, sid):
        uid  = int(get_jwt_identity())
        role = get_jwt().get("role")
        seance = Seance.query.get_or_404(sid)

        if role == "ENSEIGNANT":
            ens = _get_ens(uid)
            if not ens or seance.fk_enseignant != ens.id:
                return {"message": "Cette séance ne vous appartient pas."}, 403

        if seance.appel_verrouille:
            return {"message": "Déjà verrouillé."}, 400

        seance.appel_verrouille = True
        db.session.commit()
        return {"message": "Appel verrouillé définitivement."}, 200


class AppelExportResource(Resource):
    """Export attendance sheet as CSV for a seance."""
    @ens_required
    def get(self, sid):
        seance = Seance.query.get_or_404(sid)
        rows   = (PresenceAbsence.query
                  .filter_by(fk_seance=sid)
                  .join(Etudiant)
                  .order_by(Etudiant.nom).all())

        fmt = request.args.get("format", "csv")
        if fmt == "csv":
            return _export_appel_csv(seance, rows)
        if fmt == "pdf":
            buf, err = _export_appel_pdf(seance, rows)
            if err:
                return {"message": f"PDF indisponible: {err}"}, 500
            fname = f"appel_{seance.date_seance}_{seance.id}.pdf"
            return send_file(buf, mimetype="application/pdf",
                             as_attachment=True, download_name=fname)
        return {"message": "Format non supporté. Utilisez ?format=csv ou ?format=pdf"}, 400




def _export_appel_pdf(seance, rows):
    """PDF attendance sheet for a seance."""
    try:
        from fpdf import FPDF
    except ImportError:
        return None, "fpdf2 not installed"

    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Header band
    pdf.set_fill_color(0, 123, 189)
    pdf.rect(0, 0, 210, 32, 'F')
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(10, 6)
    pdf.cell(0, 8, "ESATIC – Feuille d'Appel")
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(10, 16)
    details = (f"{seance.matiere.nom if seance.matiere else ''} | "
               f"{seance.date_seance.strftime('%d/%m/%Y')} | "
               f"{seance.heure_debut.strftime('%H:%M')}-{seance.heure_fin.strftime('%H:%M')} | "
               f"Filière: {seance.filiere.nom if seance.filiere else ''} | "
               f"Salle: {seance.salle or 'N/A'}")
    pdf.cell(0, 6, details[:90])

    # Stats box
    presentes = sum(1 for r in rows if r.statut == "PRESENT")
    absentes  = len(rows) - presentes
    pdf.set_fill_color(232, 244, 251)
    pdf.set_text_color(0, 95, 145)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_xy(10, 36)
    pdf.cell(60, 8, f"Total: {len(rows)} étudiants", border=1, fill=True)
    pdf.cell(40, 8, f"Présents: {presentes}", border=1, fill=True)
    pdf.cell(40, 8, f"Absents: {absentes}", border=1, fill=True)
    pdf.ln(2)

    # Table header
    pdf.set_xy(10, 50)
    pdf.set_fill_color(0, 95, 145)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(10,  7, "N°",      border=0, fill=True)
    pdf.cell(28,  7, "Matricule", border=0, fill=True)
    pdf.cell(50,  7, "Nom",      border=0, fill=True)
    pdf.cell(50,  7, "Prénoms",  border=0, fill=True)
    pdf.cell(22,  7, "Statut",   border=0, fill=True)
    pdf.cell(30,  7, "Signature", border=0, fill=True)
    pdf.ln()

    # Student rows
    pdf.set_font("Helvetica", "", 8)
    for i, r in enumerate(rows, 1):
        even = i % 2 == 0
        pdf.set_fill_color(248, 251, 253) if even else pdf.set_fill_color(255, 255, 255)
        pdf.set_text_color(30, 30, 30)
        # Status colour
        if r.statut == "PRESENT":
            pdf.set_text_color(22, 163, 74)
        else:
            pdf.set_text_color(220, 38, 38)
        pdf.cell(10, 6, str(i), fill=even)
        pdf.set_text_color(30, 30, 30)
        pdf.cell(28, 6, r.etudiant.matricule[:12] if r.etudiant else "", fill=even)
        pdf.cell(50, 6, r.etudiant.nom[:20]       if r.etudiant else "", fill=even)
        pdf.cell(50, 6, r.etudiant.prenoms[:20]   if r.etudiant else "", fill=even)
        pdf.set_text_color(22, 163, 74) if r.statut == "PRESENT" else pdf.set_text_color(220, 38, 38)
        pdf.cell(22, 6, r.statut, fill=even)
        pdf.set_text_color(200, 200, 200)
        pdf.cell(30, 6, "_____________", fill=even)
        pdf.ln()

    # Footer
    pdf.set_y(-15)
    pdf.set_font("Helvetica", "I", 7)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 5, "ESATIC – Document généré automatiquement", align="C")

    import io
    try:
        pdf_bytes = bytes(pdf.output())
    except Exception:
        pdf_bytes = pdf.output(dest='S').encode('latin-1')
    buf = io.BytesIO(pdf_bytes)
    buf.seek(0)
    return buf, None

def _export_appel_csv(seance, rows):
    output = io.StringIO()
    w = csv.writer(output, delimiter=";", quotechar='"', quoting=csv.QUOTE_MINIMAL)
    w.writerow([
        f"Feuille d'appel — {seance.matiere.nom if seance.matiere else ''}",
        f"Date: {seance.date_seance.strftime('%d/%m/%Y')}",
        f"Horaire: {seance.heure_debut.strftime('%H:%M')} – {seance.heure_fin.strftime('%H:%M')}",
        f"Filière: {seance.filiere.nom if seance.filiere else ''}",
        f"Salle: {seance.salle or 'N/A'}",
    ])
    w.writerow([])
    w.writerow(["Matricule", "Nom", "Prénoms", "Statut", "Justification"])
    for r in rows:
        w.writerow([
            r.etudiant.matricule if r.etudiant else "",
            r.etudiant.nom       if r.etudiant else "",
            r.etudiant.prenoms   if r.etudiant else "",
            r.statut,
            r.statut_justif,
        ])
    output.seek(0)
    fname = f"appel_{seance.date_seance}_{seance.id}.csv"
    return send_file(
        io.BytesIO(output.getvalue().encode("utf-8-sig")),
        mimetype="text/csv",
        as_attachment=True,
        download_name=fname
    )


api.add_resource(EnseignantSeancesResource, "/enseignant/seances")
api.add_resource(AppelSeanceResource,       "/enseignant/seances/<int:sid>/appel")
api.add_resource(AppelSingleUpdateResource, "/enseignant/seances/<int:sid>/appel/<int:eid>")
api.add_resource(AppelLockResource,         "/enseignant/seances/<int:sid>/appel/lock")
api.add_resource(AppelExportResource,       "/enseignant/seances/<int:sid>/export")
