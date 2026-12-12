from flask import Flask
from backend.routes import pages
from backend.api import api

def create_app():
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static"
    )
    app.config["SECRET_KEY"] = "change-this-local-development-key"
    app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
    app.register_blueprint(pages)
    app.register_blueprint(api, url_prefix="/api")
    return app
