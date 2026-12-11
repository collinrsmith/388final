from flask import Blueprint, redirect, url_for, render_template, flash, request
from flask_login import current_user, login_required, login_user, logout_user
import base64
from io import BytesIO
from .. import bcrypt
from werkzeug.utils import secure_filename
from ..forms import RegistrationForm, LoginForm, UpdateUsernameForm, UpdateProfilePicForm
from ..models import User

users = Blueprint("users", __name__)

""" ************ User Management views ************ """


# TODO: implement
@users.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("movies.index"))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_pw = bcrypt.generate_password_hash(form.password.data).decode("utf-8")
        User(username=form.username.data, email=form.email.data, password=hashed_pw).save()
        flash("Account created! Log in now.", "success")
        return redirect(url_for("users.login"))
    return render_template("register.html", form=form)


# TODO: implement
@users.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("movies.index"))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.objects(username=form.username.data).first()
        if user is not None and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user)
            return redirect(url_for("users.account"))
        flash("Login failed. Try again.", "danger")
    return render_template("login.html", form=form)


# TODO: implement
@users.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("movies.index"))


@users.route("/account", methods=["GET", "POST"])
@login_required
def account():
    user_form = UpdateUsernameForm()
    pic_form = UpdateProfilePicForm()
    if request.method == "POST":
        if user_form.submit_username.data and user_form.validate():
            current_user.modify(username=user_form.username.data)
            current_user.save()
            flash("Username updated.", "success")
            return redirect(url_for("users.account"))
        if pic_form.submit_picture.data and pic_form.validate():
            pic = pic_form.picture.data
            if current_user.profile_pic:
                current_user.profile_pic.replace(pic, content_type=pic.content_type)
            else:
                current_user.profile_pic.put(pic, content_type=pic.content_type)
            current_user.save()
            flash("Profile picture updated.", "success")
            return redirect(url_for("users.account"))
    # TODO: handle get requests
    # if request.method == "GET":
    msg = f"Welcome back, {current_user.username}!"
    pfp = image_to_data_uri(current_user.profile_pic)
    return render_template("account.html", msg=msg, image=pfp, update_username_form=user_form, update_profile_pic_form=pic_form)

def image_to_data_uri(image_field):
    if not image_field:
        return None
    return base64.b64encode(image_field.read()).decode("utf-8")