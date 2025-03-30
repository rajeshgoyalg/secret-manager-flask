from flask import Flask, render_template, redirect, url_for, flash, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_oauthlib.client import OAuth
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
db = SQLAlchemy(app)
oauth = OAuth(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# GitHub OAuth setup
github = oauth.remote_app(
    'github',
    consumer_key=os.getenv('GITHUB_CLIENT_ID'),
    consumer_secret=os.getenv('GITHUB_CLIENT_SECRET'),
    request_token_params={'scope': 'user:email'},
    base_url='https://api.github.com/',
    request_token_url=None,
    access_token_method='POST',
    access_token_url='https://github.com/login/oauth/access_token',
    authorize_url='https://github.com/login/oauth/authorize'
)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    github_id = db.Column(db.String(120), unique=True)
    username = db.Column(db.String(80), unique=True)
    role = db.Column(db.String(20))
    secrets = db.relationship('Secret', backref='owner', lazy=True)

class Secret(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(120))
    value = db.Column(db.String(500))
    environment = db.Column(db.String(50))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/login')
def login():
    return github.authorize(callback=url_for('github_callback', _external=True))

@app.route('/github-callback')
def github_callback():
    resp = github.authorized_response()
    if resp is None or resp.get('access_token') is None:
        flash('Login failed.', 'error')
        return redirect(url_for('index'))
    
    github_token = resp['access_token']
    github_user = github.get('user', token=(github_token,)).data
    
    user = User.query.filter_by(github_id=str(github_user['id'])).first()
    if not user:
        user = User(github_id=str(github_user['id']), 
                   username=github_user['login'],
                   role='user')
        db.session.add(user)
        db.session.commit()
    
    login_user(user)
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
@login_required
def dashboard():
    users = User.query.all()
    secrets = Secret.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', users=users, secrets=secrets)

@app.route('/secret', methods=['POST'])
@login_required
def create_secret():
    key = request.form.get('key')
    value = request.form.get('value')
    environment = request.form.get('environment')
    
    secret = Secret(key=key, value=value, environment=environment, user_id=current_user.id)
    db.session.add(secret)
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/secret/<int:id>', methods=['DELETE'])
@login_required
def delete_secret(id):
    secret = Secret.query.get_or_404(id)
    if secret.user_id != current_user.id:
        return {'error': 'Unauthorized'}, 403
    db.session.delete(secret)
    db.session.commit()
    return {'status': 'success'}

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)
