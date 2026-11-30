"""Flask web interface for managing multiple warehouses."""

import math

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from src.varasto import Varasto


def create_app():
    """Create the warehouse application."""
    application = Flask(__name__)
    application.config["SECRET_KEY"] = "warehouse-development-key"
    application.config["WAREHOUSES"] = {}

    @application.get("/")
    def index():
        """Show all warehouses and their stock balances."""
        warehouses = application.config["WAREHOUSES"]
        return render_template(
            "index.html",
            warehouses=sorted(warehouses.items()),
        )

    @application.post("/warehouses")
    def create_warehouse():
        """Create a warehouse from the submitted name and capacity."""
        name = request.form.get("name", "").strip()
        volume = _positive_number(request.form.get("volume", ""))
        if not name or volume is None:
            flash("Anna varastolle nimi ja positiivinen tilavuus.", "error")
            return redirect(url_for("index"))

        warehouses = application.config["WAREHOUSES"]
        warehouse_id = max(warehouses, default=0) + 1
        warehouses[warehouse_id] = {"name": name, "storage": Varasto(volume)}
        flash(f"Varasto {name} luotiin.", "success")
        return redirect(url_for("index"))

    @application.post("/warehouses/<int:warehouse_id>/<action>")
    def update_stock(warehouse_id, action):
        """Add stock to or remove stock from a warehouse."""
        warehouses = application.config["WAREHOUSES"]
        if warehouse_id not in warehouses:
            abort(404)
        if action not in ("add", "remove"):
            abort(404)

        amount = _positive_number(request.form.get("amount", ""))
        if amount is None:
            flash("Anna positiivinen määrä.", "error")
            return redirect(url_for("index"))

        warehouse = warehouses[warehouse_id]
        if action == "add":
            warehouse["storage"].lisaa_varastoon(amount)
            message = f"Varastoon {warehouse['name']} lisättiin tavaraa."
            flash(message, "success")
        else:
            removed = warehouse["storage"].ota_varastosta(amount)
            message = f"Varastosta {warehouse['name']} poistettiin {removed:g}."
            flash(message, "success")
        return redirect(url_for("index"))

    return application


def _positive_number(value):
    """Parse a finite positive number, returning None for invalid input."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number) or number <= 0:
        return None
    return number


app = create_app()
