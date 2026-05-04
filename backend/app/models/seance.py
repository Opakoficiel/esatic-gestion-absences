from ..extensions import db
from datetime import datetime

APPEL_LOCK_MINUTES = 30   # minutes after submission before auto-lock

class Seance(db.Model):
    __tablename__ = "seances"

    id               = db.Column(db.Integer, primary_key=True)
    date_seance      = db.Column(db.Date, nullable=False)
    heure_debut      = db.Column(db.Time, nullable=False)
    heure_fin        = db.Column(db.Time, nullable=False)
    salle            = db.Column(db.String(50))
    # Appel state
    appel_soumis_le  = db.Column(db.DateTime)           # when first submitted
    appel_verrouille = db.Column(db.Boolean, default=False)  # hard lock after 30 min
    fk_matiere       = db.Column(db.Integer, db.ForeignKey("matieres.id"),    nullable=False)
    fk_enseignant    = db.Column(db.Integer, db.ForeignKey("enseignants.id"), nullable=False)
    fk_filiere       = db.Column(db.Integer, db.ForeignKey("filieres.id"),    nullable=False)
    created_at       = db.Column(db.DateTime, default=datetime.utcnow)

    matiere    = db.relationship("Matiere",    back_populates="seances")
    enseignant = db.relationship("Enseignant", back_populates="seances")
    filiere    = db.relationship("Filiere",    back_populates="seances")
    presences  = db.relationship("PresenceAbsence", back_populates="seance",
                                 cascade="all, delete-orphan", lazy="dynamic")

    @property
    def minutes_since_submission(self):
        if not self.appel_soumis_le:
            return None
        delta = datetime.utcnow() - self.appel_soumis_le
        return int(delta.total_seconds() / 60)

    @property
    def can_edit(self):
        """True if appel was submitted less than 30 min ago."""
        m = self.minutes_since_submission
        if m is None:
            return False
        return m < APPEL_LOCK_MINUTES and not self.appel_verrouille

    @property
    def minutes_remaining(self):
        m = self.minutes_since_submission
        if m is None:
            return 0
        remaining = APPEL_LOCK_MINUTES - m
        return max(0, remaining)

    def __repr__(self):
        return f"<Seance {self.date_seance}>"
