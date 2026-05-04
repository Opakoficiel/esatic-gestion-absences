from ..extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class User(db.Model):
    __tablename__ = "users"

    id            = db.Column(db.Integer, primary_key=True)
    email         = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role          = db.Column(db.String(20), nullable=False, default="ETUDIANT")
    nom_complet   = db.Column(db.String(200))   # pour admins
    is_active     = db.Column(db.Boolean, default=True)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    etudiant   = db.relationship("Etudiant",   back_populates="user", uselist=False)
    enseignant = db.relationship("Enseignant", back_populates="user", uselist=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_display_name(self):
        if self.etudiant:
            return f"{self.etudiant.prenoms or ''} {self.etudiant.nom or ''}".strip()
        if self.enseignant:
            return f"{self.enseignant.prenoms or ''} {self.enseignant.nom or ''}".strip()
        return self.nom_complet or self.email.split('@')[0]

    def __repr__(self):
        return f"<User {self.email} [{self.role}]>"
