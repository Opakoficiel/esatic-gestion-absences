from ..extensions import ma
from ..models import (User, Filiere, Etudiant, ParentTuteur,
                      Enseignant, Matiere, Seance, PresenceAbsence)
from marshmallow import fields

class LoginSchema(ma.Schema):
    email    = fields.Email(required=True)
    password = fields.String(required=True, load_only=True)

class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model   = User
        exclude = ("password_hash",)
        load_instance = True

class FiliereSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Filiere; load_instance = True; include_fk = True

class ParentTuteurSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = ParentTuteur; load_instance = True

class EtudiantSchema(ma.SQLAlchemyAutoSchema):
    filiere = ma.Nested(FiliereSchema, dump_only=True)
    class Meta:
        model = Etudiant; load_instance = True; include_fk = True

class EnseignantSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Enseignant; load_instance = True; include_fk = True

class MatiereSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Matiere; load_instance = True

class SeanceSchema(ma.SQLAlchemyAutoSchema):
    matiere        = ma.Nested(MatiereSchema,    dump_only=True)
    enseignant     = ma.Nested(EnseignantSchema, dump_only=True)
    filiere        = ma.Nested(FiliereSchema,    dump_only=True)
    appel_soumis_le = fields.DateTime(format="iso", dump_only=True, allow_none=True)
    class Meta:
        model = Seance; load_instance = True; include_fk = True

class PresenceAbsenceSchema(ma.SQLAlchemyAutoSchema):
    etudiant = ma.Nested(EtudiantSchema, dump_only=True)
    seance   = ma.Nested(SeanceSchema,   dump_only=True)
    class Meta:
        model = PresenceAbsence; load_instance = True; include_fk = True
