from flask import Blueprint, render_template, current_app, send_from_directory, url_for, redirect
from app.aws import aws
import os

main_bp = Blueprint('main', __name__)

def get_movies_from_db():
    try:
        dynamodb = aws.get_resource('dynamodb')
        table = dynamodb.Table('Movies')
        response = table.scan()
        items = response.get('Items', [])
        
        for item in items:
            item['id'] = int(item['id'])
            # Use our internal proxy route for images
            filename = item['image_key'].split('/')[-1]
            item['image'] = url_for('main.poster_proxy', filename=filename)
        return items
    except Exception as e:
        print(f"Error fetching movies: {e}")
        return []

@main_bp.route('/poster/<filename>')
def poster_proxy(filename):
    # Try local backup first (fastest and most reliable in this setup)
    backup_dir = os.path.join(current_app.static_folder, 'img', 'backup')
    if os.path.exists(os.path.join(backup_dir, filename)):
        return send_from_directory(backup_dir, filename)
    
    # Fallback: Redirect to S3 public URL
    bucket = current_app.config['S3_BUCKET']
    public_endpoint = current_app.config['AWS_S3_PUBLIC_URL']
    return redirect(f"{public_endpoint}/{bucket}/posters/{filename}")

@main_bp.route('/')
def index():
    all_movies = get_movies_from_db()
    # Limit to 8 movies on home page
    movies = all_movies[:8]
    has_more = len(all_movies) > 8
    
    dynamodb = aws.get_resource('dynamodb')
    genres_table = dynamodb.Table('Genres')
    all_genres = genres_table.scan().get('Items', [])
    
    # Limit to 5 genres + "All" on home page
    genres = all_genres[:5]
    other_genres = all_genres[5:]
    
    return render_template('index.html', 
                         movies=movies, 
                         genres=genres, 
                         other_genres=other_genres,
                         has_more=has_more)

@main_bp.route('/movies')
def all_movies():
    movies = get_movies_from_db()
    dynamodb = aws.get_resource('dynamodb')
    genres_table = dynamodb.Table('Genres')
    genres = genres_table.scan().get('Items', [])
    return render_template('movies_all.html', movies=movies, genres=genres)

@main_bp.route('/movie/<int:movie_id>')
def movie_detail(movie_id):
    movies = get_movies_from_db()
    movie = next((m for m in movies if m['id'] == movie_id), None)
    if movie:
        return render_template('detail.html', movie=movie)
    return "Movie not found", 404

@main_bp.route('/now-showing')
def now_showing():
    all_movies = get_movies_from_db()
    movies = [m for m in all_movies if m.get('status') != 'Coming Soon']
    return render_template('movies_all.html', movies=movies, title="Now Showing")

@main_bp.route('/coming-soon')
def coming_soon():
    all_movies = get_movies_from_db()
    movies = [m for m in all_movies if m.get('status') == 'Coming Soon']
    return render_template('movies_all.html', movies=movies, title="Coming Soon")
