from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Database connection
def connect_db():
    conn = sqlite3.connect('hostel.db')
    conn.row_factory = sqlite3.Row
    return conn

# Create tables
def create_tables():

    conn = connect_db()
    cur = conn.cursor()

    cur.execute('''
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_number TEXT,
            capacity INTEGER,
            occupied INTEGER DEFAULT 0
        )
    ''')

    cur.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            age INTEGER,
            course TEXT,
            room_id INTEGER,
            FOREIGN KEY(room_id) REFERENCES rooms(id)
        )
    ''')

    conn.commit()
    conn.close()

create_tables()

# Home page
@app.route('/')
def index():
    return render_template('index.html')

# Add rooms
@app.route('/add_rooms')
def add_rooms():

    conn = connect_db()

    existing = conn.execute('SELECT COUNT(*) FROM rooms').fetchone()[0]

    if existing == 0:

        rooms = [
            ('101', 3, 0),
            ('102', 2, 0),
            ('103', 4, 0)
        ]

        conn.executemany('''
            INSERT INTO rooms(room_number, capacity, occupied)
            VALUES (?, ?, ?)
        ''', rooms)

        conn.commit()

    conn.close()

    return redirect('/rooms')

# Add student
@app.route('/add_student', methods=['GET', 'POST'])
def add_student():

    conn = connect_db()

    rooms = conn.execute('''
        SELECT * FROM rooms
        WHERE occupied < capacity
    ''').fetchall()

    if request.method == 'POST':

        name = request.form['name']
        age = request.form['age']
        course = request.form['course']
        room_id = request.form['room_id']

        conn.execute('''
            INSERT INTO students(name, age, course, room_id)
            VALUES (?, ?, ?, ?)
        ''', (name, age, course, room_id))

        conn.execute('''
            UPDATE rooms
            SET occupied = occupied + 1
            WHERE id = ?
        ''', (room_id,))

        conn.commit()
        conn.close()

        return redirect('/students')

    return render_template('add_student.html', rooms=rooms)

# View students
@app.route('/students')
def students():

    conn = connect_db()

    students = conn.execute('''
        SELECT students.*, rooms.room_number
        FROM students
        JOIN rooms ON students.room_id = rooms.id
    ''').fetchall()

    conn.close()

    return render_template('students.html', students=students)

# View rooms
@app.route('/rooms')
def rooms():

    conn = connect_db()

    rooms = conn.execute('SELECT * FROM rooms').fetchall()

    conn.close()

    return render_template('rooms.html', rooms=rooms)

if __name__ == '__main__':
    app.run(debug=True)