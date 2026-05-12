import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from forms import RegistrationForm, LoginForm, LectureForm
from models import db, User, Lecture

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///lecturesync.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
@login_required
def index():
    search = request.args.get('search', '')
    speaker_filter = request.args.get('speaker', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    query = Lecture.query.filter_by(user_id=current_user.id)
    if search:
        query = query.filter(
            db.or_(Lecture.title.contains(search), Lecture.notes.contains(search), Lecture.transcript.contains(search))
        )
    if speaker_filter:
        query = query.filter(Lecture.speaker.contains(speaker_filter))
    if date_from:
        query = query.filter(Lecture.date >= date_from)
    if date_to:
        query = query.filter(Lecture.date <= date_to)
    lectures = query.order_by(Lecture.date.desc()).all()
    return render_template('index.html', lectures=lectures, search=search, speaker_filter=speaker_filter, date_from=date_from, date_to=date_to)

@app.route('/lecture/new', methods=['GET', 'POST'])
@login_required
def new_lecture():
    form = LectureForm()
    if form.validate_on_submit():
        lecture = Lecture(
            title=form.title.data,
            date=form.date.data,
            speaker=form.speaker.data,
            notes=form.notes.data,
            transcript=form.transcript.data,
            user_id=current_user.id
        )
        db.session.add(lecture)
        db.session.commit()
        flash('Lecture added!', 'success')
        return redirect(url_for('index'))
    return render_template('index.html', form=form, lectures=Lecture.query.filter_by(user_id=current_user.id).all())

@app.route('/lecture/<int:id>')
@login_required
def lecture_detail(id):
    lecture = Lecture.query.get_or_404(id)
    if lecture.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    return render_template('lecture.html', lecture=lecture)

@app.route('/lecture/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_lecture(id):
    lecture = Lecture.query.get_or_404(id)
    if lecture.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    form = LectureForm(obj=lecture)
    if form.validate_on_submit():
        lecture.title = form.title.data
        lecture.date = form.date.data
        lecture.speaker = form.speaker.data
        lecture.notes = form.notes.data
        lecture.transcript = form.transcript.data
        db.session.commit()
        flash('Lecture updated!', 'success')
        return redirect(url_for('index'))
    return render_template('index.html', form=form, lectures=Lecture.query.filter_by(user_id=current_user.id).all(), edit_id=id)

@app.route('/lecture/<int:id>/delete', methods=['POST'])
@login_required
def delete_lecture(id):
    lecture = Lecture.query.get_or_404(id)
    if lecture.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    db.session.delete(lecture)
    db.session.commit()
    flash('Lecture deleted.', 'info')
    return redirect(url_for('index'))

@app.route('/font-size', methods=['POST'])
@login_required
def update_font_size():
    size = request.form.get('font_size', 16)
    try:
        size = int(size)
        if size < 10 or size > 40:
            size = 16
    except:
        size = 16
    current_user.font_size = size
    db.session.commit()
    return redirect(request.referrer or url_for('index'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        flash('Invalid username or password.', 'danger')
    return render_template('base.html', form=form, login_active=True)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        existing = User.query.filter_by(username=form.username.data).first()
        if existing:
            flash('Username already taken.', 'danger')
            return render_template('base.html', form=form, register_active=True)
        user = User(username=form.username.data, password_hash=generate_password_hash(form.password.data))
        db.session.add(user)
        db.session.commit()
        flash('Account created! You can now log in.', 'success')
        return redirect(url_for('login'))
    return render_template('base.html', form=form, register_active=True)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out.', 'info')
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
