from core.config import config
from flask import Blueprint, g, escape, session, redirect, render_template, request, jsonify, Response, flash
from app import DAO
from Misc.functions import *

from Controllers.UserManager import UserManager

user_view = Blueprint('user_routes', __name__, template_folder='/templates')

user_manager = UserManager(DAO)

@user_view.route('/', methods=['GET'])
def home():
        g.bg = 1

        user_manager.user.set_session(session, g)
        print(g.user)

        return render_template('home.html', g=g)


@user_view.route('/signin', methods=['GET', 'POST'])
@user_manager.user.redirect_if_login
def signin():
        if request.method == 'POST':
                _form = request.form
                email = str(_form["email"])
                password = str(_form["password"])

                # UPDATED: config se lengths uthayi hain
                if len(email) < config.get("MIN_EMAIL_LENGTH") or len(password) < config.get("MIN_PASSWORD_LENGTH"):
                        return render_template('signin.html', error="Email and password are required and must meet length requirements")

                d = user_manager.signin(email, hash(password))

                if d and len(d)>0:
                        session['user'] = int(d['id'])

                        return redirect("/")

                return render_template('signin.html', error="Email or password incorrect")


        return render_template('signin.html')


@user_view.route('/signup', methods=['GET', 'POST'])
@user_manager.user.redirect_if_login
def signup():
        if request.method == 'POST':
                name = request.form.get('name')
                email = request.form.get('email')
                password = request.form.get('password')

                # UPDATED: Name, Email aur Password teeno ki length config se check ho rahi hai
                if len(name) < config.get("MIN_NAME_LENGTH") or \
                   len(email) < config.get("MIN_EMAIL_LENGTH") or \
                   len(password) < config.get("MIN_PASSWORD_LENGTH"):
                        return render_template('signup.html', error="All fields must meet the minimum length requirements")

                new_user = user_manager.signup(name, email, hash(password))

                if new_user == "already_exists":
                        return render_template('signup.html', error="User already exists with this email")


                return render_template('signup.html', msg = "You've been registered!")


        return render_template('signup.html')


@user_view.route('/signout/', methods=['GET'])
@user_manager.user.login_required
def signout():
        user_manager.signout()

        return redirect("/", code=302)

@user_view.route('/user/', methods=['GET'])
@user_manager.user.login_required
def show_user(id=None):
        user_manager.user.set_session(session, g)

        if id is None:
                id = int(user_manager.user.uid())

        d = user_manager.get(id)
        mybooks = user_manager.getBooksList(id)

        return render_template("profile.html", user=d, books=mybooks, g=g)

@user_view.route('/user', methods=['POST'])
@user_manager.user.login_required
def update():
        user_manager.user.set_session(session, g)

        _form = request.form
        name = str(_form["name"])
        email = str(_form["email"])
        password = str(_form["password"])
        bio = str(_form["bio"])

        # UPDATED: Update ke waqt bhi validation config se ho rahi hai
        if len(name) < config.get("MIN_NAME_LENGTH") or \
           len(email) < config.get("MIN_EMAIL_LENGTH") or \
           len(password) < config.get("MIN_PASSWORD_LENGTH"):
                flash('Validation failed: Information too short.')
                return redirect("/user/")

        user_manager.update(name, email, hash(password), bio, user_manager.user.uid())

        flash('Your info has been updated!')
        return redirect("/user/")
