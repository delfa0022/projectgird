from flask import Flask, render_template, request, redirect, session
import json
import os
import hashlib
from datetime import timedelta

app = Flask(__name__)
app.secret_key = 'projectgrid_gizli_anahtar_2026'
app.permanent_session_lifetime = timedelta(minutes=30)

USERS_FILE = os.path.join(os.path.dirname(__file__), 'users.json')
CODES_FILE = os.path.join(os.path.dirname(__file__), 'codes.json')

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def get_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, 'r') as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f)

def get_codes():
    if not os.path.exists(CODES_FILE):
        return []
    with open(CODES_FILE, 'r') as f:
        return json.load(f)

def save_codes(codes):
    with open(CODES_FILE, 'w') as f:
        json.dump(codes, f)

@app.route('/')
def index():
    if 'user' not in session:
        return redirect('/login')
    session.modified = True
    return render_template('index.html', username=session['user'])

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        action = request.form.get('action')
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        users = get_users()

        if action == 'login':
            hashed = hash_password(password)
            if username not in users or users[username]['password'] != hashed:
                error = 'Kullanıcı adı veya şifre hatalı.'
            else:
                session.permanent = True
                session['user'] = username
                return redirect('/')

        elif action == 'register':
            password2 = request.form.get('password2', '')
            invite_code = request.form.get('invite_code', '').strip()
            codes = get_codes()

            if not username or not password:
                error = 'Tüm alanları doldur.'
            elif password != password2:
                error = 'Şifreler eşleşmiyor.'
            elif len(password) < 4:
                error = 'Şifre en az 4 karakter olmalı.'
            elif username in users:
                error = 'Bu kullanıcı adı alınmış.'
            elif invite_code not in codes:
                error = 'Geçersiz davet kodu.'
            else:
                users[username] = {'password': hash_password(password)}
                save_users(users)
                codes.remove(invite_code)
                save_codes(codes)
                session.permanent = True
                session['user'] = username
                return redirect('/')

    return render_template('login.html', error=error)

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if 'user' not in session:
        return redirect('/login')
    session.modified = True
    error = None
    success = None
    users = get_users()
    username = session['user']

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'change_password':
            old_pass = request.form.get('old_password', '')
            new_pass = request.form.get('new_password', '')
            new_pass2 = request.form.get('new_password2', '')
            if users[username]['password'] != hash_password(old_pass):
                error = 'Mevcut şifre hatalı.'
            elif new_pass != new_pass2:
                error = 'Yeni şifreler eşleşmiyor.'
            elif len(new_pass) < 4:
                error = 'Şifre en az 4 karakter olmalı.'
            else:
                users[username]['password'] = hash_password(new_pass)
                save_users(users)
                success = 'Şifre başarıyla değiştirildi.'

        elif action == 'change_username':
            new_username = request.form.get('new_username', '').strip()
            if not new_username:
                error = 'Kullanıcı adı boş olamaz.'
            elif new_username in users:
                error = 'Bu kullanıcı adı alınmış.'
            else:
                users[new_username] = users.pop(username)
                save_users(users)
                session['user'] = new_username
                success = 'Kullanıcı adı değiştirildi.'

        elif action == 'delete_account':
            confirm = request.form.get('confirm', '')
            if confirm != username:
                error = 'Hesap adını doğru girmelisin.'
            else:
                users.pop(username)
                save_users(users)
                session.clear()
                return redirect('/login')

    return render_template('settings.html', username=session['user'], error=error, success=success)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/admin/codes', methods=['GET', 'POST'])
def admin_codes():
    if request.args.get('key') != 'pg_admin_2026':
        return 'Yetkisiz', 403
    codes = get_codes()
    if request.method == 'POST':
        new_code = request.form.get('code', '').strip()
        if new_code and new_code not in codes:
            codes.append(new_code)
            save_codes(codes)
    return render_template('admin_codes.html', codes=codes)

if __name__ == '__main__':
    app.run(debug=True)