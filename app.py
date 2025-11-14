from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
# Secret key used to sign session cookies. In production, use a long random value and keep secret.
app.secret_key = os.environ.get("FLASK_SECRET", "dev-secret-key")

# SQLite database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


db = SQLAlchemy(app)

# User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)



# Create the database tables (first run will create users.db)
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    if session.get('user'):
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        # Basic validation
        if not username or not password:
            flash('Please enter both username and password.')
            return redirect(url_for('register'))

        # Check if user already exists
        if User.query.filter_by(username=username).first():
            flash('Username already taken. Choose another one.')
            return redirect(url_for('register'))

        # Hash the password (do NOT store raw password)
        password_hash = generate_password_hash(password)  # PBKDF2 by default

        # Create and save user
        new_user = User(username=username, password_hash=password_hash)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful. Please log in.')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        user = User.query.filter_by(username=username).first()
        if not user or not check_password_hash(user.password_hash, password):
            flash('Invalid username or password.')
            return redirect(url_for('login'))

        # Successful login: store username in session
        session['user'] = user.username
        flash('Logged in successfully.')
        return redirect(url_for('dashboard'))

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if not session.get('user'):
        flash('Please log in first.')
        return redirect(url_for('login'))
    return render_template('dashboard.html', username=session.get('user'))

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('You have been logged out.')
    return redirect(url_for('login'))
    # --- users management routes (add to app.py) ---
from flask import jsonify  # add at top of file if not already imported

@app.route('/users')
def users():
    if not session.get('user'):
        flash('Please log in first.')
        return redirect(url_for('login'))

    # fetch all users
    all_users = User.query.order_by(User.id.desc()).all()
    return render_template('users.html', users=all_users)

@app.route('/users/create', methods=['POST'])
def create_user():
    if not session.get('user'):
        flash('Please log in first.')
        return redirect(url_for('login'))

    username = request.form.get('username', '').strip()
    password = request.form.get('password', '')

    if not username or not password:
        flash('Provide both username and password.')
        return redirect(url_for('users'))

    if User.query.filter_by(username=username).first():
        flash('Username already exists.')
        return redirect(url_for('users'))

    password_hash = generate_password_hash(password)
    new_user = User(username=username, password_hash=password_hash)
    db.session.add(new_user)
    db.session.commit()
    flash(f'User "{username}" created.')
    return redirect(url_for('users'))

@app.route('/users/edit/<int:user_id>', methods=['POST'])
def edit_user(user_id):
    if not session.get('user'):
        flash('Please log in first.')
        return redirect(url_for('login'))

    user = User.query.get_or_404(user_id)
    username = request.form.get('username', '').strip()
    new_password = request.form.get('password', '')

    if not username:
        flash('Username cannot be empty.')
        return redirect(url_for('users'))

    # If username changed, ensure uniqueness
    if username != user.username and User.query.filter_by(username=username).first():
        flash('Username is already taken.')
        return redirect(url_for('users'))

    user.username = username
    if new_password:
        user.password_hash = generate_password_hash(new_password)

    db.session.commit()
    flash(f'User "{username}" updated.')
    return redirect(url_for('users'))

@app.route('/users/delete/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    if not session.get('user'):
        flash('Please log in first.')
        return redirect(url_for('login'))

    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash(f'User "{user.username}" deleted.')
    return redirect(url_for('users'))
# --- end users management ---

@app.route('/testimonial')
def testimonial():
    if not session.get('user'):
        flash('Please log in first.')
        return redirect(url_for('login'))

    # --- Client Testimonials ---
    client_testimonials = [
        {
            "author": "Anthony",
            "text": (
                "Working with Mugdha has been and continues to be a pleasure. "
                "She is highly responsive, engaged, and determined to do her best on all tasks. "
                "She is both quick to understand new subject matter and diligent in her desire to "
                "\"master\" it, not just know enough to understand it. "
                "I hope to continue working with her for many years."
            ),
            "role": "Client"
        },
        {
            "author": "Romit",
            "text": "Great work so far — consistent, detail-oriented, and professional throughout! I am very happy",
            "role": "Client"
        }
    ]

    # --- Team Testimonials ---
    team_testimonials = [
        {"author": "Teammate 1", "text": "You are not leader who just orders to their team members. You are that leader who try to grow all together.", "avatar": None},
        {"author": "Teammate 2", "text": "Hardworking and dedicated tester", "avatar": None},
        {"author": "Teammate 3", "text": "You are the best teacher in zCon. In my whole IT experience", "avatar": None},
        {"author": "Teammate 4", "text": "Mugdha mam will test, not a single bug will miss out in her eyes due to which we try to learn and write code thinking all scenarios.", "avatar": None},
    ]

    return render_template('testimonial.html', clients=client_testimonials, team=team_testimonials)

@app.route('/project_details')
def project_details():
    if not session.get('user'):
        flash('Please log in first.')
        return redirect(url_for('login'))
    
    return render_template('project_details.html')

@app.route('/profile')
def profile():
    """Display the logged-in user's profile."""
    if not session.get('user'):
        flash('Please log in first.')
        return redirect(url_for('login'))

    # Fetch current user info
    user = User.query.filter_by(username=session.get('user')).first()
    if not user:
        flash('User not found.')
        return redirect(url_for('dashboard'))

    return render_template('profile.html', user=user)

@app.route('/achievements')
def achievements():
    if not session.get('user'):
        flash('Please log in first.')
        return redirect(url_for('login'))

    # Render achievements template
    return render_template('achievements.html', username=session.get('user'))


# Run the app
if __name__ == '__main__':
    app.run(debug=True)
