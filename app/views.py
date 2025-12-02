'''
Nous avons rencontré une erreur 404 Not Found lorsque nous avons ajouté les classes et les fonctions ici. 
Pour éviter de perdre du temps, nous avons décidé de placer tout le contenu de l'application dans app.py.





from flask import Flask, render_template
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField,RadioField,SelectField 
from wtforms.validators import InputRequired,Email,Length,Regexp,EqualTo 
from flask_sqlalchemy  import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask import redirect, url_for, request
from flask import flash, redirect, render_template, url_for
from app import app
import sqlite3
import base64
from flask import Flask
from config import Configuration 
from flask_bootstrap import Bootstrap



app = Flask(__name__)
db = SQLAlchemy(app)
app.config['SECRET_KEY'] = 'gazelle'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///C:/Users/X1 Carbon/lav/app/database.db'

bootstrap = Bootstrap(app)



login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    firstname = db.Column(db.String(15))
    lastname = db.Column(db.String(15))
    email = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(80))
    phonenumber = db.Column(db.Integer)
    role = db.Column(db.String(10))


class RegisterForm(FlaskForm):
    firstname = StringField('firstname', validators=[InputRequired()])
    lastname = StringField('lastname', validators=[InputRequired()])
    email = StringField('email', validators=[InputRequired(), Email(), Length(max=50)])
    password = PasswordField('password', validators=[InputRequired(), Length(min=8, max=80), Regexp('^(?=.*[a-zA-Z])(?=.*\d).+$')])
    passwordConfirm = PasswordField('passwordConfirm', validators=[InputRequired(), Length(min=8, max=80),EqualTo('password', message='Passwords must match')])
    phonenumber = StringField('phonenumber', validators=[InputRequired(), Length(min=10, max=10), Regexp('^\d+$')])
    role = RadioField('role', choices=[('user', 'User'), ('admin', 'Admin')], validators=[InputRequired()])
    
 
 
class LoginForm(FlaskForm):
    email = StringField('email', validators=[InputRequired(),Email(), Length(max=50)])
    password = PasswordField('password', validators=[InputRequired(), Length(min=8, max=80)])
    remember = BooleanField('remember me')


class EditForm(FlaskForm):
    firstname = StringField('firstname')
    lastname = StringField('lastname')
    email = StringField('email', validators=[Email(), Length(max=50)])
    password = PasswordField('password', validators=[Length(min=8, max=80), Regexp('^(?=.*[a-zA-Z])(?=.*\d).+$')])
    phonenumber = StringField('phonenumber', validators=[Length(min=9, max=9), Regexp('^\d+$')])


@app.route('/he')
def home():
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            if check_password_hash(user.password, form.password.data):
                login_user(user, remember=form.remember.data)
                if user.role=='admin':
                    return redirect(url_for('dashboard'))
                if user.role=='user':
                    return redirect(url_for('profile'))
        else :
            error = 'Invalid username or password !'
                

    return render_template('login.html', form=form,error=error)




@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', id=current_user.id)



@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html', id=current_user.id)



@app.route('/editinfo', methods=['GET', 'POST'])
@login_required
def editinfo():
    form = EditForm()
    if form.validate_on_submit():
        return redirect(url_for('save', firstname=form.firstname.data, lastname=form.lastname.data, email=form.email.data, password=form.password.data,phonenumber=form.phonenumber.data))
    return render_template('editinfo.html', form=form, id=current_user.id)





@app.route('/save', methods=['POST'])
@login_required
def save():
    firstname = request.form.get('firstname')
    lastname = request.form.get('lastname')
    email = request.form.get('email')
    password = request.form.get('password')
    phonenumber = request.form.get('phonenumber')
    user = User.query.filter_by(id=current_user.id).first()
    user.firstname = firstname
    user.lastname =lastname
    user.email = email
    if password:
          user.password = generate_password_hash(password)
  
    user.phonenumber = phonenumber
    db.session.commit()
    return render_template('profile.html', id=current_user.id)



@app.route('/book', methods=['GET', 'POST'])
def book():
        return "Python function called!"



@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))





@app.route('/signup', methods=['GET', 'POST'])
def signup():
    error = None
    form = RegisterForm()

    if form.validate_on_submit():
       
        user = User.query.filter_by(email=form.email.data).first()
        if not user:
            hashed_password = generate_password_hash(form.password.data)

            new_user = User(firstname=form.firstname.data,
                lastname=form.lastname.data,
                email=form.email.data,
                password=hashed_password,
                phonenumber=form.phonenumber.data,
                role=form.role.data)  

            db.session.add(new_user)
            db.session.commit()
            login_user(new_user)
            return redirect(url_for('profile'))

        else:
            error = 'Le compte existe déjà !'

    return render_template('signup.html', form=form,error=error)



    


@app.route('/livre')
def livre():
    return render_template('livre.html')


@app.route('/music')
def music():
    return render_template('musique.html')

@app.route('/cinema')
def cinema():
    return render_template('cinema.html')


@app.route('/pfmusic')
@login_required
def pfmusic():
    return render_template('pfmusic.html')


@app.route('/recherche', methods=['POST'])
def search_publications():
    category = request.form['choices-single-defaul']
    keywords = request.form['keywords']


    print(category,keywords)


    # Vérifie si aucun mot-clé n'a été saisi
    if not keywords.strip() and category=="Category":
        # Redirige vers la page d'accueil avec une alerte
        return render_template('index.html', alert='Veuillez remplir le champ de recherche')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Construisez votre requête SQL en fonction des critères de recherche
    if not keywords.strip():
        # Si aucun mot-clé n'est saisi, recherchez toutes les publications de la catégorie spécifiée
        query = "SELECT * FROM publications WHERE type = ?"
        cursor.execute(query, (category,))
    else:
        # Si des mots-clés sont saisis, recherchez les publications correspondant à la catégorie et aux mots-clés
        query = "SELECT * FROM publications WHERE (titre LIKE ? OR editeur LIKE ?) AND (type = ?)"
        cursor.execute(query, ('%' + keywords + '%', '%' + keywords + '%', category))
        

    publications = cursor.fetchall()
    print(publications)
   # publications_with_base64 = []
    
    for publication in publications:
        
        publication_id, titre, editeur, type = publication
        #image_base64 = base64.b64encode(image_data).decode('utf-8') if image_data else None
        #publications_with_base64.append((publication_id, titre, editeur, type, image_base64))
    
    conn.close()

    # Vérifie si des publications ont été trouvées
    if not publications:
        # Redirige vers la page de recherche avec une alerte
        return render_template('recherche.html', alert='Aucun résultat trouvé')

    return render_template('recherche.html', publications=publications)


'''









