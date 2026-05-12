from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from app.aws import aws
from functools import wraps
from werkzeug.security import generate_password_hash
import boto3
from boto3.dynamodb.conditions import Attr
import os

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session or session.get('role') != 'admin':
            flash('Akses admin diperlukan')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/admin')
@admin_required
def dashboard():
    dynamodb = aws.get_resource('dynamodb')
    movies_table = dynamodb.Table('Movies')
    bookings_table = dynamodb.Table('Bookings')
    
    movies = movies_table.scan().get('Items', [])
    bookings = bookings_table.scan().get('Items', []) # In real app, maybe limit/sort
    
    return render_template('admin/dashboard.html', movies=movies, bookings=bookings)

@admin_bp.route('/admin/movie/add', methods=['GET', 'POST'])
@admin_required
def add_movie():
    dynamodb = aws.get_resource('dynamodb')
    
    if request.method == 'POST':
        title = request.form.get('title')
        genre = request.form.getlist('genre')
        rating = request.form.get('rating')
        duration = request.form.get('duration')
        synopsis = request.form.get('synopsis')
        cast = request.form.get('cast')
        schedules = request.form.getlist('schedules')
        assigned_studios = request.form.getlist('studios')
        
        status = request.form.get('status', 'Now Showing')
        table = dynamodb.Table('Movies')
        
        # Get max ID for auto-increment simulation
        movies_list = table.scan().get('Items', [])
        new_id = max([int(m['id']) for m in movies_list]) + 1 if movies_list else 1
        
        image_key = None
        file = request.files.get('poster')
        if file and file.filename != '':
            filename = file.filename
            image_key = f"posters/{filename}"
            backup_dir = os.path.join(current_app.static_folder, 'img', 'backup')
            os.makedirs(backup_dir, exist_ok=True)
            backup_path = os.path.join(backup_dir, filename)
            file.save(backup_path)
            s3 = aws.get_client('s3')
            s3.upload_file(backup_path, current_app.config['S3_BUCKET'], image_key, ExtraArgs={'ACL': 'public-read'})
            
        table.put_item(Item={
            'id': new_id,
            'title': title,
            'genre': ", ".join(genre) if isinstance(genre, list) else genre,
            'genres_list': genre,
            'rating': rating,
            'duration': duration,
            'synopsis': synopsis,
            'cast': cast,
            'schedules': schedules,
            'studios': assigned_studios,
            'image_key': image_key,
            'status': status
        })
        
        flash('Film berhasil ditambahkan')
        return redirect(url_for('admin.dashboard'))
            
    genres_table = dynamodb.Table('Genres')
    studios_table = dynamodb.Table('Studios')
    genres = genres_table.scan().get('Items', [])
    studios = studios_table.scan().get('Items', [])
    
    return render_template('admin/movie_form.html', genres=genres, studios=studios)

@admin_bp.route('/admin/genres', methods=['GET', 'POST'])
@admin_required
def manage_genres():
    dynamodb = aws.get_resource('dynamodb')
    table = dynamodb.Table('Genres')
    
    if request.method == 'POST':
        genre_name = request.form.get('name')
        if genre_name:
            table.put_item(Item={
                'id': genre_name,
                'name': genre_name
            })
            flash('Genre berhasil ditambahkan')
            return redirect(url_for('admin.manage_genres'))
            
    genres = table.scan().get('Items', [])
    return render_template('admin/genres.html', genres=genres)

@admin_bp.route('/admin/genres/delete/<string:genre_id>')
@admin_required
def delete_genre(genre_id):
    dynamodb = aws.get_resource('dynamodb')
    table = dynamodb.Table('Genres')
    table.delete_item(Key={'id': genre_id})
    flash('Genre berhasil dihapus')
    return redirect(url_for('admin.manage_genres'))

@admin_bp.route('/admin/studios', methods=['GET', 'POST'])
@admin_required
def manage_studios():
    dynamodb = aws.get_resource('dynamodb')
    table = dynamodb.Table('Studios')
    
    if request.method == 'POST':
        studio_name = request.form.get('name')
        capacity = request.form.get('capacity')
        if studio_name and capacity:
            table.put_item(Item={
                'id': studio_name,
                'name': studio_name,
                'capacity': int(capacity)
            })
            flash('Studio berhasil ditambahkan')
            return redirect(url_for('admin.manage_studios'))
            
    studios = table.scan().get('Items', [])
    return render_template('admin/studios.html', studios=studios)

@admin_bp.route('/admin/studios/delete/<string:studio_id>')
@admin_required
def delete_studio(studio_id):
    dynamodb = aws.get_resource('dynamodb')
    table = dynamodb.Table('Studios')
    table.delete_item(Key={'id': studio_id})
    flash('Studio berhasil dihapus')
    return redirect(url_for('admin.manage_studios'))

@admin_bp.route('/admin/studios/layout/<string:studio_id>', methods=['GET', 'POST'])
@admin_required
def manage_studio_layout(studio_id):
    dynamodb = aws.get_resource('dynamodb')
    table = dynamodb.Table('Studios')
    studio = table.get_item(Key={'id': studio_id}).get('Item')
    
    if not studio:
        flash('Studio tidak ditemukan')
        return redirect(url_for('admin.manage_studios'))
    
    if request.method == 'POST':
        selected_seats = request.form.getlist('seats')
        table.update_item(
            Key={'id': studio_id},
            UpdateExpression="SET seats = :s, capacity = :c",
            ExpressionAttributeValues={
                ':s': selected_seats,
                ':c': len(selected_seats)
            }
        )
        flash(f'Layout {studio_id} berhasil diperbarui. Total kursi: {len(selected_seats)}')
        return redirect(url_for('admin.manage_studios'))
    
    # Generate default grid if seats don't exist
    current_seats = studio.get('seats', [])
    rows = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
    cols = range(1, 13)
    
    return render_template('admin/studio_layout.html', studio=studio, current_seats=current_seats, rows=rows, cols=cols)

@admin_bp.route('/admin/movie/edit/<int:movie_id>', methods=['GET', 'POST'])
@admin_required
def edit_movie(movie_id):
    dynamodb = aws.get_resource('dynamodb')
    table = dynamodb.Table('Movies')
    movie = table.get_item(Key={'id': movie_id}).get('Item')
    if not movie:
        flash('Film tidak ditemukan')
        return redirect(url_for('admin.dashboard'))

    # Get genres and studios for form
    genres_table = dynamodb.Table('Genres')
    studios_table = dynamodb.Table('Studios')
    genres = genres_table.scan().get('Items', [])
    studios = studios_table.scan().get('Items', [])

    if request.method == 'POST':
        title = request.form.get('title')
        genre = request.form.getlist('genre') # Now a list
        rating = request.form.get('rating')
        duration = request.form.get('duration')
        synopsis = request.form.get('synopsis')
        cast = request.form.get('cast')
        schedules = request.form.getlist('schedules')
        assigned_studios = request.form.getlist('studios')
        
        file = request.files.get('poster')
        image_key = movie.get('image_key') # keep old by default
        if file and file.filename != '':
            filename = file.filename
            image_key = f"posters/{filename}"
            backup_dir = os.path.join(current_app.static_folder, 'img', 'backup')
            os.makedirs(backup_dir, exist_ok=True)
            backup_path = os.path.join(backup_dir, filename)
            file.save(backup_path)
            s3 = aws.get_client('s3')
            s3.upload_file(backup_path, current_app.config['S3_BUCKET'], image_key, ExtraArgs={'ACL': 'public-read'})
            
        status = request.form.get('status', 'Now Showing')
        
        table.put_item(Item={
            'id': movie_id,
            'title': title,
            'genre': ", ".join(genre) if isinstance(genre, list) else genre, # For backward compatibility in index
            'genres_list': genre,
            'rating': rating,
            'duration': duration,
            'synopsis': synopsis,
            'cast': cast,
            'schedules': schedules,
            'studios': assigned_studios,
            'image_key': image_key,
            'status': status
        })
        
        flash('Film berhasil diperbarui')
        return redirect(url_for('admin.dashboard'))
        
    return render_template('admin/edit_movie.html', movie=movie, genres=genres, studios=studios)

@admin_bp.route('/admin/movie/delete/<int:movie_id>')
@admin_required
def delete_movie(movie_id):
    dynamodb = aws.get_resource('dynamodb')
    table = dynamodb.Table('Movies')
    table.delete_item(Key={'id': movie_id})
    flash('Film berhasil dihapus')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/admin/validate-ticket', methods=['GET', 'POST'])
@admin_required
def validate_ticket():
    dynamodb = aws.get_resource('dynamodb')
    bookings_table = dynamodb.Table('Bookings')
    
    booking_data = None
    # Handle GET request with ticket_id param (from list below)
    search_id = request.args.get('ticket_id') or request.form.get('ticket_id', '').strip()
    
    if search_id:
        # Clean ID: remove '#' and '024' suffix if present
        clean_id = search_id.replace('#', '')
        if clean_id.endswith('024'):
            clean_id = clean_id[:-3]
            
        response = bookings_table.get_item(Key={'id': clean_id})
        if 'Item' in response:
            booking_data = response['Item']
            
            if request.method == 'POST':
                action = request.form.get('action')
                if action == 'validate':
                    booking_data['status'] = 'Used'
                    bookings_table.put_item(Item=booking_data)
                    flash(f'Tiket {search_id} BERHASIL divalidasi!')
                elif action == 'reject':
                    booking_data['status'] = 'Rejected'
                    bookings_table.put_item(Item=booking_data)
                    flash(f'Tiket {search_id} telah DITOLAK!')
        elif request.method == 'POST':
            flash(f'Tiket {search_id} tidak ditemukan!')
    
    # Fetch all bookings for the list at the bottom
    all_bookings = bookings_table.scan().get('Items', [])
                
    return render_template('admin/validate.html', booking=booking_data, bookings=all_bookings)

@admin_bp.route('/admin/members')
@admin_required
def manage_members():
    dynamodb = aws.get_resource('dynamodb')
    table = dynamodb.Table('Users')
    # Filter to only show users with role 'user'
    response = table.scan(FilterExpression=Attr('role').eq('user'))
    members = response.get('Items', [])
    return render_template('admin/members.html', members=members)

@admin_bp.route('/admin/members/edit/<string:email>', methods=['GET', 'POST'])
@admin_required
def edit_member(email):
    dynamodb = aws.get_resource('dynamodb')
    users_table = dynamodb.Table('Users')
    
    response = users_table.get_item(Key={'email': email})
    member = response.get('Item')
    
    if not member:
        flash('Member tidak ditemukan')
        return redirect(url_for('admin.manage_members'))
    
    if request.method == 'POST':
        new_email = request.form.get('email')
        username = request.form.get('username')
        phone = request.form.get('phone')
        password = request.form.get('password')
        
        # Prepare data
        updated_data = {
            'email': new_email if new_email else email,
            'username': username,
            'phone': phone,
            'role': member.get('role', 'user')
        }
        
        if password:
            updated_data['password'] = generate_password_hash(password)
        else:
            updated_data['password'] = member.get('password')
            
        if new_email and new_email != email:
            # Check if new email exists
            check_response = users_table.get_item(Key={'email': new_email})
            if 'Item' in check_response:
                flash('Email baru sudah terdaftar')
                return render_template('admin/edit_member.html', member=member)
                
            # Update Bookings table if email changes
            bookings_table = dynamodb.Table('Bookings')
            bookings_response = bookings_table.scan(FilterExpression=Attr('user').eq(email))
            user_bookings = bookings_response.get('Items', [])
            
            with bookings_table.batch_writer() as batch:
                for booking in user_bookings:
                    booking['user'] = new_email
                    batch.put_item(Item=booking)
            
            # Delete old user and create new one
            users_table.delete_item(Key={'email': email})
            users_table.put_item(Item=updated_data)
            flash(f'Member {email} berhasil diperbarui (Email diubah ke {new_email})')
        else:
            users_table.put_item(Item=updated_data)
            flash(f'Member {email} berhasil diperbarui')
            
        return redirect(url_for('admin.manage_members'))
        
    return render_template('admin/edit_member.html', member=member)

@admin_bp.route('/admin/members/delete/<string:email>')
@admin_required
def delete_member(email):
    dynamodb = aws.get_resource('dynamodb')
    table = dynamodb.Table('Users')
    table.delete_item(Key={'email': email})
    flash(f'Member {email} berhasil dihapus')
    return redirect(url_for('admin.manage_members'))
