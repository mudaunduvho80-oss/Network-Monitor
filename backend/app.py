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
    app.register_blueprint(pages)
    app.register_blueprint(api, url_prefix="/api")
    return app
