from flask import request
from flask_restful import Resource
from flask_jwt_extended import (
    create_access_token, create_refresh_token,
    jwt_required, get_jwt_identity, get_jwt
)
from ...models  import User
from ...schemas import LoginSchema
from ...extensions import db
from . import api

login_schema = LoginSchema()

class LoginResource(Resource):
    def post(self):
        data = request.get_json()
        errors = login_schema.validate(data)
        if errors:
            return {"errors": errors}, 400
        user = User.query.filter_by(email=data["email"]).first()
        if not user or not user.check_password(data["password"]):
            return {"message": "Email ou mot de passe incorrect."}, 401
        if not user.is_active:
            return {"message": "Compte désactivé."}, 403
        access_token  = create_access_token(
            identity=str(user.id),
            additional_claims={"role": user.role}
        )
        refresh_token = create_refresh_token(identity=str(user.id))
        return {
            "access_token":   access_token,
            "refresh_token":  refresh_token,
            "user": {"id": user.id, "email": user.email, "role": user.role}
        }, 200

class RefreshResource(Resource):
    @jwt_required(refresh=True)
    def post(self):
        uid  = get_jwt_identity()
        user = User.query.get(int(uid))
        if not user:
            return {"message": "Utilisateur introuvable."}, 404
        return {"access_token": create_access_token(
            identity=str(user.id),
            additional_claims={"role": user.role}
        )}, 200

class MeResource(Resource):
    @jwt_required()
    def get(self):
        uid  = get_jwt_identity()
        user = User.query.get(int(uid))
        if not user:
            return {"message": "Utilisateur introuvable."}, 404
        profile = {
            "id": user.id, "email": user.email, "role": user.role,
            "display_name": user.get_display_name()
        }
        if user.etudiant:
            e = user.etudiant
            profile["etudiant"] = {
                "id": e.id, "matricule": e.matricule,
                "nom": e.nom, "prenoms": e.prenoms,
                "fk_filiere": e.fk_filiere,
                "filiere": {"id": e.filiere.id, "nom": e.filiere.nom} if e.filiere else None
            }
        if user.enseignant:
            en = user.enseignant
            profile["enseignant"] = {"id": en.id, "nom": en.nom, "prenoms": en.prenoms}
        return profile, 200

    @jwt_required()
    def put(self):
        uid  = get_jwt_identity()
        user = User.query.get(int(uid))
        data = request.get_json()
        if not user.check_password(data.get("current_password", "")):
            return {"message": "Mot de passe actuel incorrect."}, 400
        user.set_password(data["new_password"])
        db.session.commit()
        return {"message": "Mot de passe mis à jour."}, 200

api.add_resource(LoginResource,   "/auth/login")
api.add_resource(RefreshResource, "/auth/refresh")
api.add_resource(MeResource,      "/auth/me")
