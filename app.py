
from flask import Flask, request, redirect
import psycopg2
import time

app = Flask(__name__)

# Connect to PostgreSQL
def get_db():
    return psycopg2.connect(
        host="db",
        database="studentdb",
        user="admin",
        password="admin"
    )

# Create student table
def create_table():
    for i in range(10):
        try:
            conn = get_db()
            cur = conn.cursor()

            cur.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100),
                    email VARCHAR(100),
                    course VARCHAR(100)
                )
            """)

            conn.commit()
            cur.close()
            conn.close()
            print("Database connected and table created!")
            return

        except Exception as e:
            print("Waiting for database...", e)
            time.sleep(3)

    raise Exception("Could not connect to PostgreSQL")


# Home page - Display students
@app.route('/')
def home():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM students")
    students = cur.fetchall()

    cur.close()
    conn.close()

    html = """
    <h1>Student Management System</h1>

    <h2>Add Student</h2>

    <form action="/add" method="POST">
        Name: <input type="text" name="name" required><br><br>
        Email: <input type="email" name="email" required><br><br>
        Course: <input type="text" name="course" required><br><br>
        <button type="submit">Add Student</button>
    </form>

    <h2>Student List</h2>

    <table border="1" cellpadding="10">
        <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Email</th>
            <th>Course</th>
            <th>Action</th>
        </tr>
    """

    for s in students:
        html += f"""
        <tr>
            <td>{s[0]}</td>
            <td>{s[1]}</td>
            <td>{s[2]}</td>
            <td>{s[3]}</td>
            <td>
                <form action="/delete/{s[0]}" method="POST">
                    <button type="submit">Delete</button>
                </form>
            </td>
        </tr>
        """

    html += "</table>"
    html += '<br><a href="/db-check">Check Database Connection</a>'

    return html


# Add student
@app.route('/add', methods=['POST'])
def add():
    name = request.form['name']
    email = request.form['email']
    course = request.form['course']

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO students (name, email, course) VALUES (%s, %s, %s)",
        (name, email, course)
    )

    conn.commit()
    cur.close()
    conn.close()

    return redirect('/')


# Delete student
@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("DELETE FROM students WHERE id = %s", (id,))

    conn.commit()
    cur.close()
    conn.close()

    return redirect('/')


# Check PostgreSQL connection
@app.route('/db-check')
def db_check():
    try:
        conn = get_db()
        cur = conn.cursor()

        cur.execute("SELECT version()")
        version = cur.fetchone()[0]

        cur.close()
        conn.close()

        return "<h2>PostgreSQL Connected Successfully!</h2><p>" + version + "</p>"

    except Exception as e:
        return "Database Connection Failed: " + str(e)


if __name__ == '__main__':
    create_table()
    app.run(host='0.0.0.0', port=5000)

