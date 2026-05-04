from ..extensions import db

class Matiere(db.Model):
    __tablename__ = "matieres"

    id   = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    nom  = db.Column(db.String(150), nullable=False)
    credits = db.Column(db.Integer, default=0)
    volume_horaire = db.Column(db.Integer, default=0)  # heures

    seances = db.relationship("Seance", back_populates="matiere", lazy="dynamic")

    def __repr__(self):
        return f"<Matiere {self.code}>"
