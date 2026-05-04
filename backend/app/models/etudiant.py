from ..extensions import db

class Etudiant(db.Model):
    __tablename__ = "etudiants"

    id          = db.Column(db.Integer, primary_key=True)
    matricule   = db.Column(db.String(30), unique=True, nullable=False)
    nom         = db.Column(db.String(100), nullable=False)
    prenoms     = db.Column(db.String(150), nullable=False)
    sexe        = db.Column(db.String(1))   # M | F
    telephone   = db.Column(db.String(20))
    fk_filiere  = db.Column(db.Integer, db.ForeignKey("filieres.id"), nullable=False)
    fk_user     = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True)

    filiere   = db.relationship("Filiere",  back_populates="etudiants")
    user      = db.relationship("User",     back_populates="etudiant")
    presences = db.relationship("PresenceAbsence", back_populates="etudiant", lazy="dynamic")
    parents   = db.relationship("ParentEtudiant",  back_populates="etudiant", lazy="dynamic",
                                cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Etudiant {self.matricule} – {self.nom}>"
