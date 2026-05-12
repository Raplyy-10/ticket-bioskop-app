from flask import Blueprint, render_template, request, redirect, url_for, session, current_app, flash
import os
import boto3
from app.aws import aws
from app.routes.main import get_movies_from_db

booking_bp = Blueprint('booking', __name__)

@booking_bp.route('/select-seats/<int:movie_id>/<string:time>')
def select_seats(movie_id, time):
    movies = get_movies_from_db()
    movie = next((m for m in movies if m['id'] == movie_id), None)
    
    if movie:
        # Get studio layout
        dynamodb = aws.get_resource('dynamodb')
        studios_table = dynamodb.Table('Studios')
        
        # Use first assigned studio or default
        studio_id = movie.get('studios', [None])[0]
        studio = None
        if studio_id:
            studio = studios_table.get_item(Key={'id': studio_id}).get('Item')
        
        # If no studio or layout, default to standard grid in template
        studio_seats = studio.get('seats') if studio else None
        
        return render_template('seats.html', 
                             movie=movie, 
                             time=time, 
                             studio=studio, 
                             studio_seats=studio_seats)
                             
    return "Film tidak ditemukan", 404

@booking_bp.route('/book', methods=['POST'])
def book():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
        
    movie_title = request.form.get('movie_title')
    seats = request.form.get('seats')
    time = request.form.get('time')
    price = request.form.get('price')
    
    # Save Booking to DynamoDB
    try:
        dynamodb = aws.get_resource('dynamodb')
        table = dynamodb.Table('Bookings')
        
        booking_id = f"CG-{session['user'][:3]}-{os.urandom(2).hex()}" # Simple ID
        
        table.put_item(Item={
            'id': booking_id,
            'user': session['user'],
            'movie': movie_title,
            'seats': seats,
            'time': time,
            'price': price
        })

        # Send SQS Notification
        sqs = aws.get_client('sqs')
        queue_url = sqs.get_queue_url(QueueName='booking-notifications')['QueueUrl']
        sqs.send_message(
            QueueUrl=queue_url,
            MessageBody=f"New Booking: {movie_title} by {session['user']} for seats {seats}"
        )
        
        return redirect(url_for('booking.success', booking_id=booking_id))
    except Exception as e:
        print(f"Booking Error: {e}")
        return "Kesalahan Internal", 500

@booking_bp.route('/success')
def success():
    booking_id = request.args.get('booking_id')
    return render_template('success.html', booking_id=booking_id)

@booking_bp.route('/my-tickets')
def my_tickets():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
        
    try:
        dynamodb = aws.get_resource('dynamodb')
        table = dynamodb.Table('Bookings')
        # Scan for user bookings (FilterExpression)
        response = table.scan(FilterExpression=boto3.dynamodb.conditions.Attr('user').eq(session['user']))
        
        bookings = response.get('Items', [])
        return render_template('my_tickets.html', bookings=bookings)
    except Exception as e:
        print(f"Tickets Error: {e}")
        return render_template('my_tickets.html', bookings=[])

@booking_bp.route('/clear-history')
def clear_history():
    if 'user' not in session:
        return redirect(url_for('auth.login'))
        
    try:
        dynamodb = aws.get_resource('dynamodb')
        table = dynamodb.Table('Bookings')
        
        # In a real app, you'd delete items matching the user
        # For simplicity in this demo, we'll just clear the session if it's there
        # but the DynamoDB items will remain unless we scan and batch delete.
        # Let's do a simple scan and delete for current user.
        response = table.scan(FilterExpression=boto3.dynamodb.conditions.Attr('user').eq(session['user']))
        items = response.get('Items', [])
        
        with table.batch_writer() as batch:
            for item in items:
                batch.delete_item(Key={'id': item['id']})
                
        flash('Riwayat berhasil dihapus')
    except Exception as e:
        print(f"Clear History Error: {e}")
        
    return redirect(url_for('booking.my_tickets'))
