from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os
import PyPDF2
import docx

app = Flask(__name__)
app.config['SECRET_KEY'] = 'homeheal_secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['UPLOAD_FOLDER'] = 'uploads'

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

if not os.path.exists('uploads'):
    os.makedirs('uploads')

# USER TABLE
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))
    blood_group = db.Column(db.String(10))
    phone = db.Column(db.String(15))
    address = db.Column(db.String(200))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

with app.app_context():
    db.create_all()

# AI SIMULATION
def ai_response(symptom):
    symptom = symptom.lower()
    if "fever" in symptom:
        return "Paracetamol - Twice daily after meals"
    elif "cold" in symptom:
        return "Cetirizine - Once at night"
    elif "headache" in symptom:
        return "Ibuprofen - After food"
    else:
        return "Consult a doctor for proper medical advice."

@app.route('/')
def home():
    return render_template("index.html")

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        hashed_password = generate_password_hash(request.form['password'])
        new_user = User(
            name=request.form['name'],
            email=request.form['email'],
            password=hashed_password,
            blood_group=request.form['blood_group'],
            phone=request.form['phone'],
            address=request.form['address']
        )
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template("register.html")

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect(url_for('home'))
        flash("Invalid credentials")
    return render_template("login.html")

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/chat', methods=['POST'])
@login_required
def chat():
    data = request.json
    message = data['message']
    response = ai_response(message)
    return jsonify({"response": response})

@app.route('/upload', methods=['POST'])
@login_required
def upload():
    file = request.files['file']
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)

    text = ""

    if file.filename.endswith('.pdf'):
        pdf = PyPDF2.PdfReader(filepath)
        for page in pdf.pages:
            text += page.extract_text()
    elif file.filename.endswith('.docx'):
        doc = docx.Document(filepath)
        for para in doc.paragraphs:
            text += para.text

    return jsonify({"extracted_text": text})

if __name__ == '__main__':
    app.run(debug=True)
