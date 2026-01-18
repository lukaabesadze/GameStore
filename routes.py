from flask import  redirect, url_for, request
from ext import db
from forms import  ProductForm
import os
from flask import render_template, redirect, url_for, request, session






@app.route("/devices-access", methods=["GET", "POST"])
def access_register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        if name and email and password:
            session["devices_access"] = True
            return redirect(url_for("devices"))

    return render_template("access_register.html")

@app.route("/devices")
def devices():
    if not session.get("devices_access"):
        return redirect(url_for("access_register"))

    return render_template("devices.html")


@app.route("/devices")
def devices():
    if not session.get("devices_allowed"):
        return redirect(url_for("devices_access"))

    return render_template(
        "devices.html",
        devices=devices_list,
        is_admin=session.get("is_admin")
    )
@app.route("/delete-device/<int:device_id>", methods=["POST"])
def delete_device(device_id):
    if not session.get("is_admin"):
        return redirect(url_for("devices"))

    global devices_list
    devices_list = [d for d in devices_list if d["id"] != device_id]

    return redirect(url_for("devices"))
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))









