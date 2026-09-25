import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
import pyrebase
import firebase_admin
from firebase_admin import credentials, firestore, storage as fb_storage
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'supersecretkey')

# Firebase config (using environment variables)
firebaseConfig = {
    "apiKey": os.getenv('FIREBASE_API_KEY'),
    "authDomain": os.getenv('FIREBASE_AUTH_DOMAIN'),
    "projectId": os.getenv('FIREBASE_PROJECT_ID'),
    "storageBucket": os.getenv('FIREBASE_STORAGE_BUCKET'),
    "messagingSenderId": os.getenv('FIREBASE_MESSAGING_SENDER_ID'),
    "appId": os.getenv('FIREBASE_APP_ID'),
    "measurementId": os.getenv('FIREBASE_MEASUREMENT_ID'),
    "databaseURL": os.getenv('FIREBASE_DATABASE_URL', "")
}

firebase = pyrebase.initialize_app(firebaseConfig)
auth = firebase.auth()

# Firebase Admin SDK (for Firestore/Storage)
cred = credentials.Certificate({
    "type": os.getenv('FIREBASE_TYPE'),
    "project_id": os.getenv('FIREBASE_PROJECT_ID'),
    "private_key_id": os.getenv('FIREBASE_PRIVATE_KEY_ID'),
    "private_key": os.getenv('FIREBASE_PRIVATE_KEY'),
    "client_email": os.getenv('FIREBASE_CLIENT_EMAIL'),
    "client_id": os.getenv('FIREBASE_CLIENT_ID'),
    "auth_uri": os.getenv('FIREBASE_AUTH_URI'),
    "token_uri": os.getenv('FIREBASE_TOKEN_URI'),
    "auth_provider_x509_cert_url": os.getenv('FIREBASE_AUTH_PROVIDER_X509_CERT_URL'),
    "client_x509_cert_url": os.getenv('FIREBASE_CLIENT_X509_CERT_URL')
})
if not firebase_admin._apps:
    firebase_admin.initialize_app(cred, {
        'storageBucket': firebaseConfig["storageBucket"]
    })
db = firestore.client()
bucket = fb_storage.bucket()



# ------------------ ROUTES ------------------

@app.route('/')
def homepage():
    return render_template('homepage.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        try:
            user = auth.create_user_with_email_and_password(email, password)
            uid = user['localId']
            db.collection('users').document(uid).set({
                'name': name,
                'email': email,
                'role': 'user',
            })
            flash('Signup successful! Please login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            error_msg = str(e)
            if 'EMAIL_EXISTS' in error_msg:
                flash('User already exists. Please login or use a different email.', 'danger')
            else:
                flash('Signup failed: ' + error_msg, 'danger')
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        try:
            user = auth.sign_in_with_email_and_password(email, password)
            uid = user['localId']
            user_doc = db.collection('users').document(uid).get()
            if user_doc.exists:
                session['user'] = {
                    'uid': uid,
                    'name': user_doc.to_dict().get('name'),
                    'email': email,
                    'role': user_doc.to_dict().get('role', 'user')
                }
                return redirect(url_for('user_dashboard'))
            else:
                flash('User not found.', 'danger')
        except Exception as e:
            error_msg = str(e)
            if 'INVALID_PASSWORD' in error_msg or 'EMAIL_NOT_FOUND' in error_msg:
                flash('Invalid email or password.', 'danger')
            else:
                flash('Login failed: ' + error_msg, 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('admin', None)
    return redirect(url_for('homepage'))

@app.route('/user_dashboard')
def user_dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('user_dashboard.html', user=session['user'])

@app.route('/profile')
def profile():
    if 'user' not in session:
        return redirect(url_for('login'))
    user_doc = db.collection('users').document(session['user']['uid']).get()
    return render_template('profile.html', user=user_doc.to_dict())

@app.route('/book_room', methods=['GET', 'POST'])
def book_room():
    if 'user' not in session:
        return redirect(url_for('login'))
    rooms = db.collection('rooms').stream()
    rooms_list = []
    for r in rooms:
        room = r.to_dict()
        room['id'] = r.id
        room['members'] = room.get('members', 0)
        room['sharing'] = int(room.get('sharing', 1))
        room['empty_beds'] = room['sharing'] - room['members']
        room['full'] = room['members'] >= room['sharing']
        room['available'] = not room['full']
        rooms_list.append(room)
    booking = db.collection('bookings').where('user_id', '==', session['user']['uid']).get()
    has_booking = len(booking) > 0
    if request.method == 'POST' and not has_booking:
        room_id = request.form['room_id']
        slip_id = request.form['slip_id']
        amount = request.form['amount']
        db.collection('bookings').add({
            'user_id': session['user']['uid'],
            'room_id': room_id,
            'slip_id': slip_id,
            'amount': amount,
            'status': 'pending',
        })
        flash('Booking request submitted!', 'success')
        return redirect(url_for('your_booking'))
    return render_template('book_room.html', rooms=rooms_list, has_booking=has_booking)

@app.route('/your_booking')
def your_booking():
    if 'user' not in session:
        return redirect(url_for('login'))
    bookings = db.collection('bookings').where('user_id', '==', session['user']['uid']).stream()
    booking_list = [b.to_dict() | {'id': b.id} for b in bookings]
    return render_template('your_booking.html', bookings=booking_list)

# ------------------ ADMIN ------------------
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == 'admin' and password == '123456':
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid admin credentials.', 'danger')
    return render_template('admin_login.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    return render_template('admin_dashboard.html')

@app.route('/all_rooms', methods=['GET', 'POST'])
def all_rooms():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    if request.method == 'POST':
        number = request.form['number']
        floor = request.form['floor']
        sharing = request.form['sharing']
        db.collection('rooms').add({
            'number': number,
            'floor': floor,
            'sharing': sharing,
            'available': True
        })
        flash('Room added!', 'success')
    rooms = db.collection('rooms').stream()
    rooms_list = [r.to_dict() | {'id': r.id} for r in rooms]
    return render_template('all_rooms.html', rooms=rooms_list)

@app.route('/delete_room/<room_id>')
def delete_room(room_id):
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    db.collection('rooms').document(room_id).delete()
    flash('Room deleted!', 'success')
    return redirect(url_for('all_rooms'))

@app.route('/users')
def users():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    users = db.collection('users').stream()
    users_list = [u.to_dict() | {'id': u.id} for u in users]
    return render_template('users.html', users=users_list)

@app.route('/delete_user/<user_id>')
def delete_user(user_id):
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    db.collection('users').document(user_id).delete()
    flash('User deleted!', 'success')
    return redirect(url_for('users'))

@app.route('/booking_requests', methods=['GET', 'POST'])
def booking_requests():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    if request.method == 'POST':
        booking_id = request.form['booking_id']
        action = request.form['action']
        booking_ref = db.collection('bookings').document(booking_id)
        booking = booking_ref.get().to_dict()
        room_ref = db.collection('rooms').document(booking['room_id'])
        room = room_ref.get().to_dict()
        if action == 'accept':
            booking_ref.update({'status': 'accepted'})
            members = room.get('members', 0) + 1
            sharing = int(room.get('sharing', 1))
            available = members < sharing
            room_ref.update({'members': members, 'available': available})
        elif action == 'reject':
            booking_ref.update({'status': 'rejected'})
    bookings = db.collection('bookings').stream()
    booking_list = []
    for b in bookings:
        data = b.to_dict()
        user = db.collection('users').document(data['user_id']).get().to_dict()
        room = db.collection('rooms').document(data['room_id']).get().to_dict()
        data['user'] = user
        data['room'] = room
        data['id'] = b.id
        booking_list.append(data)
    return render_template('booking_requests.html', bookings=booking_list)



if __name__ == '__main__':
    app.run(debug=True) 