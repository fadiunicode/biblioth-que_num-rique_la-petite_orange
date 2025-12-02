from flask import Flask, render_template, redirect, url_for, request, flash
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, RadioField, SelectField,SubmitField,FileField,DateField,IntegerField
from wtforms.validators import InputRequired, Email, Length, Regexp, EqualTo 
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import sqlite3
import base64
from config import Configuration  # type: ignore
from flask_bootstrap import Bootstrap
from datetime import datetime
from flask import flash
from flask import request
from datetime import datetime
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Configuration)
app.config['SECRET_KEY'] = 'gazelle'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///C:/Users/X1 Carbon/lav/app/database.db'

db = SQLAlchemy(app)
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
    passwordConfirm = PasswordField('passwordConfirm', validators=[InputRequired(), Length(min=8, max=80), EqualTo('password', message='Passwords must match')])
    phonenumber = StringField('phonenumber', validators=[InputRequired(), Length(min=10, max=10), Regexp('^\d+$')])
    role = RadioField('role', choices=[('user', 'User'), ('admin', 'Admin')], validators=[InputRequired()])
    

class LoginForm(FlaskForm):
    email = StringField('email', validators=[InputRequired(), Email(), Length(max=50)])
    password = PasswordField('password', validators=[InputRequired(), Length(min=8, max=80)])
    remember = BooleanField('remember me')


class EditForm(FlaskForm):
    firstname = StringField('firstname')
    lastname = StringField('lastname')
    email = StringField('email', validators=[Email(), Length(max=50)])
    password = PasswordField('password', validators=[Length(min=8, max=80), Regexp('^(?=.*[a-zA-Z])(?=.*\d).+$')])
    phonenumber = StringField('phonenumber', validators=[Length(min=9, max=9), Regexp('^\d+$')])


@app.route('/')
def index():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT typ_nom FROM types")
    categories = [row[0] for row in cursor.fetchall()]
    conn.close()
    return render_template('index.html', categories=categories)

@app.route('/about')
def about():
    return render_template('about.html')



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



@app.route('/profile')
@login_required
def profile():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT typ_nom FROM types")
    categories = [row[0] for row in cursor.fetchall()]
    conn.close()
    return render_template('profile.html', id=current_user.id,categories=categories)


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

    return render_template('signup.html', form=form, error=error)



@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            if check_password_hash(user.password, form.password.data):
                login_user(user, remember=form.remember.data)
                if user.role =='admin':
                    return redirect(url_for('dashboard'))
                if user.role == 'user':
                    return redirect(url_for('profile'))
        else:
            error = 'Invalid username or password !'

    return render_template('login.html', form=form, error=error)



@app.route('/editinfo', methods=['GET', 'POST'])
@login_required
def editinfo():
    form = EditForm()
    if form.validate_on_submit():
        return redirect(url_for('save', firstname=form.firstname.data, lastname=form.lastname.data, email=form.email.data, password=form.password.data, phonenumber=form.phonenumber.data))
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
    user.lastname = lastname
    user.email = email
    if password:
        user.password = generate_password_hash(password)
    user.phonenumber = phonenumber
    db.session.commit()

    if user.role=='admin':
        return render_template('dashboard2.html', id=current_user.id)

  
    return render_template('profile.html', id=current_user.id)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))



@app.route('/book/<int:publication_id>/<int:exe_id>', methods=['POST', 'GET'])
@login_required
def book(publication_id, exe_id):
    user_id = current_user.id
    reservation_date = datetime.now()

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    try:
     
        cursor.execute('''SELECT disponibilite FROM RESERVER WHERE exe_id = ? AND util_id = ?''', (exe_id, user_id))
        existing_reservation = cursor.fetchone()

        if existing_reservation and existing_reservation[0] != "rendu":
            flash("Vous ne pouvez pas réserver le même livre tant que vous n'avez pas rendu celui que vous avez déjà réservé.", "error")
            return redirect(url_for('profile'))

     
        cursor.execute('''INSERT INTO RESERVER(exe_id, util_id, res_date, disponibilite) 
                          VALUES (?, ?, ?, ?)''', (exe_id, user_id, reservation_date, 'emprunt'))

       
        cursor.execute('''UPDATE EXEMPLAIRES SET exe_nb = exe_nb - 1 WHERE exe_id = ?''', (exe_id,))
        
        conn.commit()
        flash("Reservation enregistrée avec succès", "success")
    except sqlite3.Error as e:
        print("Erreur lors de l'insertion de la réservation:", e)
        conn.rollback()
        flash("Erreur lors de l'enregistrement de la réservation. Veuillez réessayer.", "error")
    finally:
        conn.close()

    return redirect(url_for('profile'))


@app.route('/recherche', methods=['POST', 'GET'])
def search_publications():
    
    keywords = ''  
    category=''
    
    if request.method == 'POST':
        category = request.form.get('choices-single-defaul', '')  
        keywords = request.form.get('keywords', '')

    if not keywords.strip() and category == "Category":
            return render_template('index.html', alert='Veuillez remplir le champ de recherche')
        


    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    if not keywords.strip():
        query = "SELECT p.pub_id, e.exe_id, titre, typ_nom, aut_nom, e.exe_etat, pub_couverture FROM " \
                "publications p INNER JOIN types t ON p.typ_id=t.typ_id " \
                "INNER JOIN ecrire ec ON ec.pub_id=p.pub_id " \
                "INNER JOIN auteurs a ON a.aut_id=ec.aut_id " \
                "INNER JOIN exemplaires e ON e.pub_id = p.pub_id " \
                "WHERE (typ_nom = ?) AND exe_nb > 0"
        cursor.execute(query, (category,))
    else:
        query = "SELECT p.pub_id, e.exe_id, titre, typ_nom, aut_nom, e.exe_etat, pub_couverture FROM " \
                "publications p INNER JOIN types t ON p.typ_id=t.typ_id " \
                "INNER JOIN ecrire ec ON ec.pub_id=p.pub_id " \
                "INNER JOIN auteurs a ON a.aut_id=ec.aut_id " \
                "INNER JOIN exemplaires e ON e.pub_id = p.pub_id " \
                "WHERE (titre LIKE ? OR aut_nom LIKE ?) AND (typ_nom = ?) AND exe_nb > 0"
        cursor.execute(query, ('%' + keywords + '%', '%' + keywords + '%', category))

    publications = cursor.fetchall()
    modified_publications = []

    for pub in publications:
        modified_pub = list(pub)
        if modified_pub[6]:
            pub_couverture_blob = modified_pub[6]
            modified_pub[6] = base64.b64encode(pub_couverture_blob).decode('utf-8')
        modified_publications.append(tuple(modified_pub))

    conn.close()

    if not modified_publications:
        if current_user.is_authenticated:
            return render_template('pfrecherche.html', alert='Aucun résultat trouvé')
        else:
            return render_template('recherche.html', alert='Aucun résultat trouvé')
        
 
    
    if current_user.is_authenticated:
        return render_template('pfrecherche.html', publications=modified_publications)
     
    else:
        return render_template('recherche.html', publications=modified_publications)



@app.route('/getcdc', methods=['POST', 'GET'])
def getcdc():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT p.pub_id, e.exe_id, titre, typ_nom, aut_nom, e.exe_etat, pub_couverture " \
            "FROM reserver r " \
            "INNER JOIN exemplaires e ON r.exe_id = e.exe_id " \
            "INNER JOIN publications p ON e.pub_id = p.pub_id " \
            "INNER JOIN types t ON p.typ_id = t.typ_id " \
            "INNER JOIN ecrire ec ON ec.pub_id = p.pub_id " \
            "INNER JOIN auteurs a ON a.aut_id = ec.aut_id " \
            "GROUP BY p.pub_id, e.exe_id, titre, typ_nom, aut_nom, e.exe_etat, pub_couverture " \
            "HAVING COUNT(*) > 1")
    publications = cursor.fetchall()
    modified_publications = []
    for pub in publications:
        modified_pub = list(pub)
        pub_couverture_blob = modified_pub[6]
        if isinstance(pub_couverture_blob, bytes):
            modified_pub[6] = base64.b64encode(pub_couverture_blob).decode('utf-8')
        modified_publications.append(tuple(modified_pub))

    conn.close()

    if not modified_publications:
        return render_template('index.html', alert='Aucun résultat trouvé')

    return render_template('index.html', publications=modified_publications)


#-------------------------------------------------------------#

class TypeForm(FlaskForm):
    type = StringField('type', validators=[InputRequired()])
    submit = SubmitField("Ajouter")

class auteurForm(FlaskForm):
    nom = StringField('Nom', validators=[InputRequired()])
    datenaissance = StringField('Date de naissance')
    datedeces = StringField('Date de décès')
    nationalite = StringField('Nationalité')
    submit = SubmitField("S'inscrire")



def get_aut_from_database():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT aut_id, aut_nom FROM AUTEURS")
    authors = c.fetchall()
    conn.close()
    return authors


def get_types_from_database():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT typ_id, typ_nom FROM TYPES")
    types = c.fetchall()
    conn.close()
    return types



class PublicationForm(FlaskForm):
    titre = StringField('Titre', validators=[InputRequired()])
    pub_date = DateField('Date de publication')
    nb_pages = IntegerField('Nombre de pages')
    pub_couverture = FileField('Couverture')
    editeur = StringField('Editeur')
    type_id = SelectField('Type', coerce=int)
    auteur_id = SelectField('Auteur', coerce=int)
    submit = SubmitField("Ajouter") 
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.type_id.choices = get_types_from_database()
        self.auteur_id.choices = get_aut_from_database()


def get_pub_from_database():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT pub_id,titre FROM publications")
    pubs = c.fetchall()
    conn.close()
    return pubs

class ExemplaireForm(FlaskForm):
    exe_etat = StringField('etat')
    exe_nb = IntegerField('Nombre de exemplaires')
    pub_id = SelectField('Type', coerce=int)
    submit = SubmitField("Ajouter")

    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.pub_id.choices = get_pub_from_database()

class EmplacementForm(FlaskForm):
    numeroemplacement = IntegerField('Numéro de l\'emplacement', validators=[InputRequired()])
    submit = SubmitField("Ajouter")



@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard2.html', id=current_user.id)

@app.route('/auteur')
def auteur():
    form = auteurForm() 
    return render_template('auteurs.html', form=form) 

@app.route('/addA', methods=['POST','GET'])
def addA():
  form = auteurForm(request.form)
  if form.validate():
    nom = form.nom.data
    datenaissance = form.datenaissance.data
    datedeces = form.datedeces.data
    nationalite = form.nationalite.data
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''INSERT INTO AUTEURS(aut_nom, aut_dateN, aut_dateD, aut_nationalite) 
                    VALUES (?, ?, ?, ?)''', (nom,datenaissance, datedeces, nationalite))       
    conn.commit()
    conn.close()
    return redirect(url_for('type'))
  return render_template('types.html', form=form)    




@app.route('/type')
def type():
    form = TypeForm()  
    return render_template('types.html', form=form)
    
@app.route('/addT', methods=['POST','GET'])
def addT():
    form = TypeForm(request.form)
    if form.validate():
        type = form.type.data
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute('''INSERT INTO TYPES(typ_nom) VALUES (?)''', (type,))
        conn.commit()
        conn.close()
        return redirect(url_for('publication'))
    return render_template('publications.html', form=form)     



@app.route('/publication')
def publication():
    form = PublicationForm()
    return render_template('publications.html', form=form)

@app.route('/addP', methods=['POST', 'GET'])
def addP():
        form = PublicationForm()
    
        titre = form.titre.data
        pub_date = form.pub_date.data
        editeur = form.editeur.data
        nb_pages = form.nb_pages.data
        pub_couverture = form.pub_couverture.data  
        type_id = form.type_id.data
        auteur_id = form.auteur_id.data
        pub_couverture_data = form.pub_couverture.data.read()
        
        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        try:
          
            c.execute('''INSERT INTO PUBLICATIONS(titre, pub_date, editeur, nb_pages, pub_couverture, typ_id) 
                         VALUES (?, ?, ?, ?, ?, ?)''', (titre, pub_date, editeur, nb_pages, pub_couverture_data, type_id))
           
            pub_id = c.lastrowid

            c.execute('''INSERT INTO ECRIRE(aut_id, pub_id) VALUES (?, last_insert_rowid())''', (auteur_id,))
            conn.commit()

          
            
            print("pub")
            print(pub_id)

         
            return redirect(url_for('exemplaires', pub_id=pub_id))
        except sqlite3.Error as e:
            print("Erreur lors de l'insertion des données dans la table 'PUBLICATIONS':", e)
            conn.rollback()
        finally:
            conn.close()

        return render_template('dashboard2.html', form=form)


@app.route('/exemplaire')
def exemplaires():
    form = ExemplaireForm()
    pub_id = request.args.get('pub_id')
    return render_template('exemplaires.html', form=form,pub_id=pub_id)


@app.route('/addE', methods=['POST', 'GET'])
def addE():
    form = ExemplaireForm()
   
    if form.validate_on_submit():
        exe_etat = form.exe_etat.data
        exe_nb = form.exe_nb.data
        pub_id = form.pub_id.data 
        print(pub_id)
        
        if pub_id == -1:
            
            titre = request.form.get('titre')  
            conn = sqlite3.connect('database.db')
            c = conn.cursor()
            c.execute('''INSERT INTO PUBLICATIONS(titre) VALUES (?)''', (titre,))
            pub_id = c.lastrowid
            conn.commit()
            conn.close()

        
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute('''INSERT INTO EXEMPLAIRES(exe_etat, exe_nb, pub_id) VALUES (?, ?, ?)''', (exe_etat, exe_nb, pub_id))
        exe_id = c.lastrowid 
        conn.commit()
        conn.close()

        return redirect(url_for('emplacements', exe_id=exe_id))

    return render_template('emplacements.html', form=form)




@app.route('/emplacement')
def emplacements():
    form = ExemplaireForm()
    exe_id = request.args.get('exe_id')
    return render_template('emplacements.html', form=form,exe_id=exe_id)

@app.route('/ajouter_emplacement', methods=['POST','GET'])
def ajouter_emplacement():
    form = EmplacementForm()
    if form.validate_on_submit():
        numero_emplacement = form.numeroemplacement.data
        exe_id = request.args.get('exe_id')
        print(exe_id)

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        try:
            c.execute('''INSERT INTO EMPLACEMENTS(emp_num, exe_id) VALUES (?, ?)''', (numero_emplacement, exe_id))
            conn.commit()
            conn.close()
            print("Données insérées avec succès dans la table 'EMPLACEMENTS'.")
            return redirect(url_for('dashboard'))
        except sqlite3.Error as e:
            print("Erreur lors de l'insertion des données dans la table 'EMPLACEMENTS':", e)
            conn.rollback()  
            conn.close()

    return render_template('dashboard2.html', form=form)




@app.route('/gtab')
@login_required
def gtab():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    query = "SELECT r.exe_id, r.util_id, u.firstname, u.lastname, p.titre, s.emp_num, e.exe_etat, res_date, disponibilite FROM emplacements s INNER JOIN EXEMPLAIRES e ON s.exe_id=e.exe_id INNER JOIN publications p ON e.pub_id=p.pub_id INNER JOIN reserver r ON r.exe_id=e.exe_id INNER JOIN user u ON u.id=r.util_id"

    cursor.execute(query)
    result = cursor.fetchall()
    print(result)
    today = datetime.now().date()
    for row in result:
        res_date = datetime.strptime(row[7], '%Y-%m-%d %H:%M:%S.%f') 
        days_diff = (today - res_date.date()).days
        print(row[8])
        if days_diff > 15 and row[8] != 'rendu':
            cursor.execute("UPDATE reserver SET disponibilite='en relance' WHERE exe_id=? AND util_id=?", (row[0], row[1]))
        elif days_diff <= 15 and row[8] != 'rendu':
            cursor.execute("UPDATE reserver SET disponibilite='emprunt' WHERE exe_id=? AND util_id=?", (row[0], row[1]))
    conn.commit()
    conn.close()

    return render_template('gt.html', id=current_user.id, result=result)


  

@app.route('/modify', methods=['POST', 'GET'])
@login_required
def modify():
    if request.method == 'POST':
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        disponibilite = request.form.get('disponibilite')
        user = request.form.get('user_id')
        book = request.form.get('book_id')

        if disponibilite == 'rendu':
        
            cursor.execute("UPDATE EXEMPLAIRES SET exe_nb = exe_nb + 1 WHERE exe_id=?", (book,))

        cursor.execute("UPDATE reserver SET disponibilite=? WHERE exe_id=? AND util_id=?", (disponibilite, book, user))
       
        conn.commit()
        conn.close()  

      
        return redirect(url_for('gtab'))

 
    return render_template('gt.html', id=current_user.id)







