import os
from flask import Flask
from flask_cors import CORS
from config import config_map
from .extensions import db, jwt, ma, migrate, mail


def create_app(env="default"):
    app = Flask(__name__)
    app.config.from_object(config_map[env])

    # Upload folder
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Extensions
    db.init_app(app)
    jwt.init_app(app)
    ma.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    CORS(app, origins="*", supports_credentials=True)

    # Blueprints
    from .api.v1 import bp as api_bp
    app.register_blueprint(api_bp, url_prefix="/api/v1")

    # Serve uploaded files
    from flask import send_from_directory
    @app.route("/uploads/<path:filename>")
    def uploaded_file(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    return app
