from ..extensions import db

class ParentTuteur(db.Model):
    __tablename__ = "parents_tuteurs"

    id        = db.Column(db.Integer, primary_key=True)
    nom       = db.Column(db.String(100), nullable=False)
    prenoms   = db.Column(db.String(150))
    email     = db.Column(db.String(150))
    telephone = db.Column(db.String(20))
    lien      = db.Column(db.String(50))   # Pere, Mere, Tuteur, ...

    enfants = db.relationship("ParentEtudiant", back_populates="parent",
                              cascade="all, delete-orphan", lazy="dynamic")


class ParentEtudiant(db.Model):
    """Table d'association N-N entre ParentTuteur et Etudiant."""
    __tablename__ = "parents_etudiants"

    id           = db.Column(db.Integer, primary_key=True)
    fk_parent    = db.Column(db.Integer, db.ForeignKey("parents_tuteurs.id"), nullable=False)
    fk_etudiant  = db.Column(db.Integer, db.ForeignKey("etudiants.id"),       nullable=False)

    parent   = db.relationship("ParentTuteur", back_populates="enfants")
    etudiant = db.relationship("Etudiant",     back_populates="parents")
