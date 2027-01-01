
from flask import render_template, url_for, redirect, flash, request
from flaskinventory import app, db

from flaskinventory.forms import (
    addproduct,
    addlocation,
    moveproduct,
    editproduct,
    editlocation
)

from flaskinventory.models import Location, Product, Movement, Balance

from sqlalchemy.exc import IntegrityError
from datetime import datetime


# =====================================================
# OVERVIEW
# =====================================================

@app.route("/")
@app.route("/Overview")
def overview():

    # FETCH ALL INVENTORY BALANCES
    balance = Balance.query.all()

    # FETCH ALL PRODUCTS
    products = Product.query.all()

    # FETCH ALL LOCATIONS
    locations = Location.query.all()

    if not products:
        flash(
            "Add products to manage your inventory.",
            "info"
        )

    return render_template(
        "overview.html",
        balance=balance,
        products=products,
        locations=locations
    )


# =====================================================
# PRODUCT MANAGEMENT
# =====================================================

@app.route("/Product", methods=["GET", "POST"])
def product():

    form = addproduct()
    eform = editproduct()

    details = Product.query.all()

    if request.method == "GET" and not details:
        flash("Add products to view.", "info")

    if request.method == "POST":

        # EDIT PRODUCT
        if request.form.get("productid"):

            if eform.validate_on_submit():

                p_id = request.form.get("productid")
                old_name = request.form.get("productname")

                prod = db.session.get(Product, int(p_id))

                if prod is None:
                    flash("Product not found.", "danger")
                    return redirect(url_for("product"))

                new_name = eform.editname.data

                prod.prod_name = new_name
                prod.prod_qty = eform.editqty.data

                # UPDATE RELATED BALANCES
                Balance.query.filter_by(
                    product=old_name
                ).update({"product": new_name})

                # UPDATE MOVEMENT HISTORY
                Movement.query.filter_by(
                    pname=old_name
                ).update({"pname": new_name})

                try:

                    db.session.commit()

                    flash(
                        "Your product has been updated!",
                        "success"
                    )

                except IntegrityError:

                    db.session.rollback()

                    flash(
                        "This product already exists.",
                        "danger"
                    )

                return redirect(url_for("product"))

        # ADD PRODUCT
        elif form.validate_on_submit():

            new_product = Product(
                prod_name=form.prodname.data,
                prod_qty=form.prodqty.data
            )

            db.session.add(new_product)

            try:

                db.session.commit()

                flash(
                    f"Your product {form.prodname.data} has been added!",
                    "success"
                )

            except IntegrityError:

                db.session.rollback()

                flash(
                    "This product already exists.",
                    "danger"
                )

            return redirect(url_for("product"))

    return render_template(
        "product.html",
        title="Products",
        details=details,
        form=form,
        eform=eform
    )


# =====================================================
# LOCATION MANAGEMENT
# =====================================================

@app.route("/Location", methods=["GET", "POST"])
def loc():

    form = addlocation()
    lform = editlocation()

    details = Location.query.all()

    if request.method == "GET" and not details:
        flash("Add locations to view.", "info")

    if request.method == "POST":

        # EDIT LOCATION
        if request.form.get("locid"):

            if lform.validate_on_submit():

                loc_id = request.form.get("locid")
                old_name = request.form.get("locname")

                location = db.session.get(
                    Location,
                    int(loc_id)
                )

                if location is None:
                    flash("Location not found.", "danger")
                    return redirect(url_for("loc"))

                new_name = lform.editlocname.data

                location.loc_name = new_name

                # UPDATE RELATED BALANCES
                Balance.query.filter_by(
                    location=old_name
                ).update({"location": new_name})

                # UPDATE MOVEMENT HISTORY
                Movement.query.filter_by(
                    frm=old_name
                ).update({"frm": new_name})

                Movement.query.filter_by(
                    to=old_name
                ).update({"to": new_name})

                try:

                    db.session.commit()

                    flash(
                        "Your location has been updated!",
                        "success"
                    )

                except IntegrityError:

                    db.session.rollback()

                    flash(
                        "This location already exists.",
                        "danger"
                    )

                return redirect(url_for("loc"))

        # ADD LOCATION
        elif form.validate_on_submit():

            new_location = Location(
                loc_name=form.locname.data
            )

            db.session.add(new_location)

            try:

                db.session.commit()

                flash(
                    f"Your location {form.locname.data} has been added!",
                    "success"
                )

            except IntegrityError:

                db.session.rollback()

                flash(
                    "This location already exists.",
                    "danger"
                )

            return redirect(url_for("loc"))

    return render_template(
        "loc.html",
        title="Locations",
        details=details,
        form=form,
        lform=lform
    )


# =====================================================
# INVENTORY TRANSFERS
# =====================================================

@app.route("/Transfers", methods=["GET", "POST"])
def move():

    form = moveproduct()

    details = Movement.query.order_by(
        Movement.ts.desc()
    ).all()

    if request.method == "GET" and not details:
        flash(
            "Transfer products to view activity.",
            "info"
        )

    # PRODUCT DROPDOWN
    products = Product.query.filter(
        Product.prod_name.isnot(None)
    ).all()

    prod_list_names = [
        (p.prod_name, p.prod_name)
        for p in products
    ]

    # LOCATION DROPDOWN
    locations = Location.query.filter(
        Location.loc_name.isnot(None)
    ).all()

    location_choices = [
        (loc.loc_name, loc.loc_name)
        for loc in locations
    ]

    # DEFAULT WAREHOUSE
    warehouse_choice = [
        ("Warehouse", "Warehouse")
    ]

    src_list_names = warehouse_choice + location_choices
    dest_list_names = warehouse_choice + location_choices

    # ASSIGN DROPDOWN CHOICES
    form.mprodname.choices = prod_list_names
    form.src.choices = src_list_names
    form.destination.choices = dest_list_names

    # PROCESS TRANSFER
    if request.method == "POST" and form.validate_on_submit():

        timestamp = datetime.now()

        result = check(
            form.src.data,
            form.destination.data,
            form.mprodname.data,
            form.mprodqty.data
        )

        if result == "invalid qty":

            flash(
                "Quantity must be greater than zero.",
                "danger"
            )

        elif result == "same":

            flash(
                "Source and destination cannot be the same.",
                "danger"
            )

        elif result == "no prod":

            flash(
                "Product is not available at the source.",
                "danger"
            )

        elif result is False:

            flash(
                "Insufficient quantity at source location.",
                "danger"
            )

        elif result is True:

            movement = Movement(
                ts=timestamp,
                frm=form.src.data,
                to=form.destination.data,
                pname=form.mprodname.data,
                pqty=form.mprodqty.data
            )

            db.session.add(movement)

            try:

                db.session.commit()

                flash(
                    "Your transfer has been completed!",
                    "success"
                )

            except Exception:

                db.session.rollback()

                flash(
                    "Transfer failed. Please try again.",
                    "danger"
                )

        return redirect(url_for("move"))

    return render_template(
        "move.html",
        title="Transfers",
        form=form,
        details=details
    )


# =====================================================
# TRANSFER VALIDATION AND INVENTORY UPDATE
# =====================================================

def check(frm, to, name, qty):

    # VALIDATE QUANTITY
    if not isinstance(qty, int) or qty <= 0:
        return "invalid qty"

    # SAME SOURCE AND DESTINATION
    if frm == to:
        return "same"

    # CHECK PRODUCT
    product = Product.query.filter_by(
        prod_name=name
    ).first()

    if product is None:
        return "no prod"

    # WAREHOUSE TO LOCATION
    if frm == "Warehouse" and to != "Warehouse":

        if product.prod_qty < qty:
            return False

        balance = Balance.query.filter_by(
            location=to,
            product=name
        ).first()

        product.prod_qty -= qty

        if balance is None:

            new_balance = Balance(
                product=name,
                location=to,
                quantity=qty
            )

            db.session.add(new_balance)

        else:

            balance.quantity += qty

    # LOCATION TO WAREHOUSE
    elif to == "Warehouse" and frm != "Warehouse":

        balance = Balance.query.filter_by(
            location=frm,
            product=name
        ).first()

        if balance is None:
            return "no prod"

        if balance.quantity < qty:
            return False

        product.prod_qty += qty

        balance.quantity -= qty

    # LOCATION TO LOCATION
    else:

        source = Balance.query.filter_by(
            location=frm,
            product=name
        ).first()

        if source is None:
            return "no prod"

        if source.quantity < qty:
            return False

        destination = Balance.query.filter_by(
            location=to,
            product=name
        ).first()

        source.quantity -= qty

        if destination is None:

            new_balance = Balance(
                product=name,
                location=to,
                quantity=qty
            )

            db.session.add(new_balance)

        else:

            destination.quantity += qty

    return True


# =====================================================
# DELETE PRODUCT / LOCATION
# =====================================================

@app.route("/delete")
def delete():

    item_type = request.args.get("type")
    item_id = request.args.get("p_id")

    if not item_id or not item_id.isdigit():

        flash(
            "Invalid record ID.",
            "danger"
        )

        return redirect(url_for("overview"))

    try:

        # DELETE PRODUCT
        if item_type == "product":

            product = db.session.get(
                Product,
                int(item_id)
            )

            if product is None:

                flash(
                    "Product not found.",
                    "danger"
                )

                return redirect(url_for("product"))

            # REMOVE RELATED BALANCES
            Balance.query.filter_by(
                product=product.prod_name
            ).delete()

            # DELETE PRODUCT
            db.session.delete(product)

            db.session.commit()

            flash(
                "Your product has been deleted!",
                "success"
            )

            return redirect(url_for("product"))

        # DELETE LOCATION
        elif item_type == "location":

            location = db.session.get(
                Location,
                int(item_id)
            )

            if location is None:

                flash(
                    "Location not found.",
                    "danger"
                )

                return redirect(url_for("loc"))

            # REMOVE RELATED BALANCES
            Balance.query.filter_by(
                location=location.loc_name
            ).delete()

            # DELETE LOCATION
            db.session.delete(location)

            db.session.commit()

            flash(
                "Your location has been deleted!",
                "success"
            )

            return redirect(url_for("loc"))

        else:

            flash(
                "Invalid delete request.",
                "danger"
            )

            return redirect(url_for("overview"))

    except Exception:

        db.session.rollback()

        flash(
            "Unable to delete this record.",
            "danger"
        )

        if item_type == "product":
            return redirect(url_for("product"))

        return redirect(url_for("loc"))
