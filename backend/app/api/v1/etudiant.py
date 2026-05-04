"""
Etudiant API — justification with file/photo upload, validation.
"""
import os
from datetime import datetime
from flask import request, current_app
from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename

from ...extensions import db
from ...models import Etudiant, PresenceAbsence
from ...schemas import PresenceAbsenceSchema
from ...utils.validators import validate_required
from . import api

presence_schema  = PresenceAbsenceSchema()
presences_schema = PresenceAbsenceSchema(many=True)

ALLOWED = {"pdf", "jpg", "jpeg", "png", "heic", "webp"}
MAX_SIZE = 10 * 1024 * 1024   # 10 MB


def _ext(filename):
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


class EtudiantAbsencesResource(Resource):
    @jwt_required()
    def get(self):
        uid  = int(get_jwt_identity())
        etud = Etudiant.query.filter_by(fk_user=uid).first()
        if not etud:
            return {"message": "Profil étudiant introuvable."}, 404
        q = (PresenceAbsence.query
             .filter_by(fk_etudiant=etud.id)
             .join(PresenceAbsence.seance)
             .order_by(db.text("seances.date_seance DESC")))
        statut = request.args.get("statut")
        if statut:
            q = q.filter(PresenceAbsence.statut == statut.upper())
        absences = q.all()
        stats = {
            "total":      len(absences),
            "absents":    sum(1 for a in absences if a.statut == "ABSENT"),
            "justifiees": sum(1 for a in absences if a.statut_justif == "VALIDE"),
            "en_attente": sum(1 for a in absences if a.statut_justif == "EN_ATTENTE"),
        }
        return {"stats": stats, "absences": presences_schema.dump(absences)}, 200


class EtudiantJustifResource(Resource):
    @jwt_required()
    def post(self, pid):
        uid  = int(get_jwt_identity())
        etud = Etudiant.query.filter_by(fk_user=uid).first()
        if not etud:
            return {"message": "Profil étudiant introuvable."}, 404

        pa = PresenceAbsence.query.get_or_404(pid)
        if pa.fk_etudiant != etud.id:
            return {"message": "Accès non autorisé."}, 403
        if pa.statut != "ABSENT":
            return {"message": "Aucune absence à justifier pour cette séance."}, 400
        if pa.statut_justif in ("EN_ATTENTE", "VALIDE"):
            return {"message": "Justification déjà soumise ou validée."}, 409

        motif = (request.form.get("motif") or "").strip()
        if not motif:
            return {"errors": {"motif": ["Le motif est obligatoire."]}}, 422
        if len(motif) < 10:
            return {"errors": {"motif": ["Le motif doit contenir au moins 10 caractères."]}}, 422

        fichier_path = None
        if "fichier" in request.files:
            file = request.files["fichier"]
            if file and file.filename:
                ext = _ext(file.filename)
                if ext not in ALLOWED:
                    return {
                        "errors": {"fichier": [f"Format non accepté ({ext}). Utilisez : {', '.join(ALLOWED)}"]}
                    }, 422
                # Size check
                file.seek(0, 2)
                size = file.tell()
                file.seek(0)
                if size > MAX_SIZE:
                    return {"errors": {"fichier": ["Fichier trop volumineux (max 10 MB)."]}}, 422

                fname = secure_filename(
                    f"justif_{etud.matricule}_{pid}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.{ext}"
                )
                save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], fname)
                file.save(save_path)
                fichier_path = fname

        pa.motif_justification  = motif
        pa.statut_justif        = "EN_ATTENTE"
        pa.soumis_le            = datetime.utcnow()
        pa.fichier_justificatif = fichier_path
        db.session.commit()
        return presence_schema.dump(pa), 200


api.add_resource(EtudiantAbsencesResource, "/etudiant/absences")
api.add_resource(EtudiantJustifResource,   "/etudiant/absences/<int:pid>/justifier")
