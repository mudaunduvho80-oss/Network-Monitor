from flask import Blueprint, render_template

pages = Blueprint("pages", __name__)

PAGE_NAMES = {
    "/": "index.html",
    "/devices": "devices.html",
    "/topology": "topology.html",
    "/router": "router.html",
    "/bandwidth": "bandwidth.html",
    "/performance": "performance.html",
    "/security": "security.html",
    "/alerts": "alerts.html",
    "/reports": "reports.html",
    "/settings": "settings.html",
}

for route, template in PAGE_NAMES.items():
    endpoint = "dashboard" if route == "/" else route.strip("/").replace("-", "_")
    pages.add_url_rule(
        route,
        endpoint=endpoint,
        view_func=lambda template=template: render_template(template)
    )
