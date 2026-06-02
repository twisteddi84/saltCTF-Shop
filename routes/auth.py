from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from models import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('shop.index'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('shop.index'))
        flash('Credenciais inválidas. Tenta novamente.', 'error')
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('shop.index'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        if User.query.filter_by(username=username).first():
            flash('Username já existe.', 'error')
            return render_template('register.html')
        if User.query.filter_by(email=email).first():
            flash('Email já registado.', 'error')
            return render_template('register.html')
        # SEGURANÇA: is_admin é SEMPRE False para novos utilizadores
        user = User(username=username, email=email,
                    password=generate_password_hash(password), balance=35.0, is_admin=False)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash('Conta criada com sucesso! Bem-vindo à CTF Shop 🚩', 'success')
        return redirect(url_for('shop.index'))
    return render_template('register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
