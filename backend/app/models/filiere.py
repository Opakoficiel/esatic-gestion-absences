from ..extensions import db

class Filiere(db.Model):
    __tablename__ = "filieres"

    id     = db.Column(db.Integer, primary_key=True)
    code   = db.Column(db.String(20), unique=True, nullable=False)
    nom    = db.Column(db.String(150), nullable=False)
    niveau = db.Column(db.String(50))   # Licence 1, Master 2, ...

    etudiants = db.relationship("Etudiant", back_populates="filiere", lazy="dynamic")
    seances   = db.relationship("Seance",   back_populates="filiere", lazy="dynamic")

    def __repr__(self):
        return f"<Filiere {self.code}>"
