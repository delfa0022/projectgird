from flask import Flask, render_template, request, redirect, session
import json
import os
import hashlib

app = Flask(__name__)
app.secret_key = 'projectgrid_gizli_anahtar'

USERS_FILE = 'users.json'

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

@app.route('/')
def index():
    if 'user' not in session:
        return redirect('/login')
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
            if username not in users or users[username] != hashed:
                error = 'Kullanıcı adı veya şifre hatalı.'
            else:
                session['user'] = username
                return redirect('/')

        elif action == 'register':
            password2 = request.form.get('password2', '')
            if not username or not password:
                error = 'Tüm alanları doldur.'
            elif password != password2:
                error = 'Şifreler eşleşmiyor.'
            elif len(password) < 4:
                error = 'Şifre en az 4 karakter olmalı.'
            elif username in users:
                error = 'Bu kullanıcı adı alınmış.'
            else:
                users[username] = hash_password(password)
                save_users(users)
                session['user'] = username
                return redirect('/')

    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)