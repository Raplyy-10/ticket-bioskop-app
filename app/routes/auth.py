from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from app.aws import aws

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        username = request.form.get('username')
        phone = request.form.get('phone')
        
        dynamodb = aws.get_resource('dynamodb')
        table = dynamodb.Table('Users')
        
        # Check if user exists
        response = table.get_item(Key={'email': email})
        if 'Item' in response:
            flash('Email sudah terdaftar')
            return redirect(url_for('auth.register'))
            
        hashed_password = generate_password_hash(password)
        table.put_item(Item={
            'email': email,
            'password': hashed_password,
            'username': username,
            'phone': phone,
            'role': 'user'
        })
        
        flash('Pendaftaran berhasil')
        return redirect(url_for('auth.login'))
        
    return render_template('auth/register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        dynamodb = aws.get_resource('dynamodb')
        table = dynamodb.Table('Users')
        
        response = table.get_item(Key={'email': email})
        if 'Item' in response:
            user = response['Item']
            if check_password_hash(user['password'], password):
                session['user'] = email
                session['role'] = user.get('role', 'user')
                return redirect(url_for('main.index'))
        
        flash('Email atau kata sandi salah')
        
    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('main.index'))
