from flask import Flask, render_template, redirect, flash, url_for, session, request
from werkzeug.utils import secure_filename
import os
from models import ContactMessage
from ext import db
from models import Device, Comment
from forms import DeviceForm, CommentForm


app = Flask(__name__)
app.config["SECRET_KEY"] = "secret123"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///devices.db"
app.config["UPLOAD_FOLDER"] = "static/uploads"

db.init_app(app)

with app.app_context():
    db.create_all()





@app.route("/")
def home():
    return render_template("index.html")


@app.route("/game1", methods=["GET", "POST"])
def game1():
    return game_page("game1.html")

@app.route("/game2", methods=["GET", "POST"])
def game2():
    return game_page("game2.html")

@app.route("/game3", methods=["GET", "POST"])
def game3():
    return game_page("game3.html")

@app.route("/game4", methods=["GET", "POST"])
def game4():
    return game_page("game4.html")

@app.route("/game5", methods=["GET", "POST"])
def game5():
    return game_page("game5.html")

@app.route("/game6", methods=["GET", "POST"])
def game6():
    return game_page("game6.html")

@app.route("/game7", methods=["GET", "POST"])
def game7():
    return game_page("game7.html")

@app.route("/game8", methods=["GET", "POST"])
def game8():
    return game_page("game8.html")


def game_page(template_name):
    form = CommentForm()

    if form.validate_on_submit():
        comment = Comment(
            username=form.username.data,
            text=form.text.data
        )
        db.session.add(comment)
        db.session.commit()
        return redirect(request.path)

    comments = Comment.query.order_by(Comment.id.desc()).all()
    return render_template(template_name, form=form, comments=comments)


@app.route("/comment/delete/<int:id>", methods=["POST"])
def delete_comment(id):
    if not session.get("is_admin"):
        return redirect(request.referrer or url_for("home"))

    comment = Comment.query.get_or_404(id)
    db.session.delete(comment)
    db.session.commit()
    return redirect(request.referrer or url_for("home"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        name = request.form.get("name")
        password = request.form.get("password")

        session["is_logged"] = True
        session["is_admin"] = (name == "admin" and password == "12345")

        return redirect(url_for("devices"))

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/devices")
def devices():
    if not session.get("is_logged"):
        return redirect(url_for("login"))

    devices = Device.query.filter_by(is_active=True).all()
    return render_template(
        "devices.html",
        devices=devices,
        is_admin=session.get("is_admin", False)
    )


@app.route("/admin/add", methods=["GET", "POST"])
def add_device():
    if not session.get("is_admin"):
        return redirect(url_for("login"))

    form = DeviceForm()

    if form.validate_on_submit():
        filename = None

        if form.image.data:
            filename = secure_filename(form.image.data.filename)
            form.image.data.save(
                os.path.join(app.config["UPLOAD_FOLDER"], filename)
            )

        device = Device(
            title=form.title.data,
            description=form.description.data,
            image=f"uploads/{filename}" if filename else None,

            is_active=True
        )

        db.session.add(device)
        db.session.commit()
        return redirect(url_for("devices"))

    return render_template("add_device.html", form=form)

@app.route("/game/<int:game_id>", methods=["GET", "POST"])
def game(game_id):
    if game_id < 1 or game_id > 8:
        return redirect(url_for("home"))

    template_name = f"game{game_id}.html"
    form = CommentForm()

    if form.validate_on_submit():
        comment = Comment(
            username=form.username.data,
            text=form.text.data
        )
        db.session.add(comment)
        db.session.commit()
        return redirect(url_for("game", game_id=game_id))

    comments = Comment.query.order_by(Comment.id.desc()).all()
    return render_template(template_name, form=form, comments=comments)



@app.route('/contact', methods=['POST'])
def contact():
    msg = ContactMessage(
        email=request.form['email'],
        password=request.form['password'],
        message=request.form['message']
    )
    db.session.add(msg)
    db.session.commit()

    flash('მესიჯი წარმატებით გაიგზავნა ✅', 'success')
    return redirect(url_for('home'))

@app.route("/admin/messages")
def admin_messages():
    if not session.get("is_admin"):
        return redirect(url_for("login"))

    messages = ContactMessage.query.order_by(
        ContactMessage.id.desc()
    ).all()
    return render_template("admin_messages.html", messages=messages)
@app.route("/admin/messages/delete/<int:id>", methods=["POST"])
def delete_message(id):
    if not session.get("is_admin"):
        return redirect(url_for("login"))

    msg = ContactMessage.query.get_or_404(id)
    db.session.delete(msg)
    db.session.commit()

    return redirect(url_for("admin_messages"))

@app.route("/admin/device/edit/<int:id>", methods=["GET", "POST"])
def edit_device(id):
    if not session.get("is_admin"):
        return redirect(url_for("login"))

    device = Device.query.get_or_404(id)
    form = DeviceForm(obj=device)

    if form.validate_on_submit():
        device.title = form.title.data
        device.description = form.description.data

        if form.image.data:
            filename = secure_filename(form.image.data.filename)
            form.image.data.save(
                os.path.join(app.config["UPLOAD_FOLDER"], filename)
            )
            device.image = f"uploads/{filename}"

        db.session.commit()
        return redirect(url_for("devices"))

    return render_template("edit_device.html", form=form, device=device)



@app.route("/admin/device/delete/<int:id>", methods=["POST"])
def delete_device(id):
    if not session.get("is_admin"):
        return redirect(url_for("login"))

    device = Device.query.get_or_404(id)
    device.is_active = False
    db.session.commit()

    return redirect(url_for("devices"))

@app.route("/admin/trash")
def trash():
    if not session.get("is_admin"):
        return redirect(url_for("login"))

    devices = Device.query.filter_by(is_active=False).all()
    return render_template("trash.html", devices=devices)


@app.route("/admin/device/restore/<int:id>", methods=["POST"])
def restore(id):
    if not session.get("is_admin"):
        return redirect(url_for("login"))

    device = Device.query.get_or_404(id)
    device.is_active = True
    db.session.commit()

    return redirect(url_for("trash"))


@app.route('/device/<int:id>')
def device_detail(id):
    device = Device.query.get_or_404(id)
    return render_template('device_detail.html', device=device)






if __name__ == "__main__":
    app.run(debug=True)
