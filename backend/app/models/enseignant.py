from ..extensions import db

class Enseignant(db.Model):
    __tablename__ = "enseignants"

    id         = db.Column(db.Integer, primary_key=True)
    nom        = db.Column(db.String(100), nullable=False)
    prenoms    = db.Column(db.String(150))
    specialite = db.Column(db.String(150))
    diplome    = db.Column(db.String(100))
    sexe       = db.Column(db.String(1))
    telephone  = db.Column(db.String(20))
    fk_user    = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True)

    user    = db.relationship("User",   back_populates="enseignant")
    seances = db.relationship("Seance", back_populates="enseignant", lazy="dynamic")

    def __repr__(self):
        return f"<Enseignant {self.nom} {self.prenoms}>"
