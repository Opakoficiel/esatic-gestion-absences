from ..extensions import db
from datetime import datetime

class PresenceAbsence(db.Model):
    __tablename__ = "presences_absences"

    id                   = db.Column(db.Integer, primary_key=True)
    statut               = db.Column(db.String(10), nullable=False,
                                     default="PRESENT")  # PRESENT | ABSENT  (retard supprimé)
    motif_justification  = db.Column(db.Text)
    statut_justif        = db.Column(db.String(20), default="AUCUN")
                           # AUCUN | EN_ATTENTE | VALIDE | REFUSE
    fichier_justificatif = db.Column(db.String(255))
    soumis_le            = db.Column(db.DateTime)
    traite_le            = db.Column(db.DateTime)
    commentaire_admin    = db.Column(db.Text)
    fk_seance            = db.Column(db.Integer, db.ForeignKey("seances.id"),   nullable=False)
    fk_etudiant          = db.Column(db.Integer, db.ForeignKey("etudiants.id"), nullable=False)
    created_at           = db.Column(db.DateTime, default=datetime.utcnow)

    seance   = db.relationship("Seance",   back_populates="presences")
    etudiant = db.relationship("Etudiant", back_populates="presences")

    __table_args__ = (
        db.UniqueConstraint("fk_seance", "fk_etudiant", name="uq_seance_etudiant"),
    )

    def __repr__(self):
        return f"<PA {self.statut} étudiant={self.fk_etudiant}>"
