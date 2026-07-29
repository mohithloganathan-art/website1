from flask import Flask, jsonify, request
import mysql.connector as ms

# Database Connection
try:
    con = ms.connect(
        host="localhost",
        user="root",
        password="mohith@1411",
        database="mohith"
    )
    # Using buffered=True fixes fetching issues, dictionary=True gives nice key-value formatting
    cur = con.cursor(dictionary=True, buffered=True)
    print("✅ Database connected successfully!")
except Exception as e:
    print(f"❌ Database connection failed: {e}")

app = Flask(__name__)

# --- FIX CACHE AND STRING CONVERSION ---
def query(sql_string, params=(), one=False):
    """Executes a select query and returns the results."""
    if not isinstance(params, tuple):
        params = (params,)
    
    # Safely convert old code string brackets to MySQL standard parameters
    sql_string = sql_string.replace("{}", "%s")
    
    try:
        con.commit() # ⚡ CRITICAL FIX: Forces Flask to see changes made manually in MySQL
        cur.execute(sql_string, params)
        if one:
            return cur.fetchone()
        return cur.fetchall()
    except Exception as e:
        print(f"Query Error: {e}")
        return None

def insert_db(sql_string, params=()):
    """Executes an insert query and commits it."""
    sql_string = sql_string.replace("{}", "%s")
    cur.execute(sql_string, params)
    con.commit()

# --- ROUTES ---

@app.route('/api/student/<int:student_id>', methods=['GET'])
def get_student(student_id):
    s = "select name,email,grade from students where rollno={}"
    student = query(s, (student_id,), one=True)

    if student:
        return jsonify(student), 200
    return jsonify({"error": "student not found"}), 404


@app.route('/api/student/<int:student_id>/attendance', methods=['GET'])
def get_attendence(student_id):
    s = "select date,status from attendance where rollno={} order by date DESC"
    sql = s 
    records = query(sql, (student_id,))
    return jsonify(records), 200


@app.route('/api/student/add', methods=['POST'])
def add_student():
    data = request.json
    s = 'insert into students(name,email,password,grade) values("{}", "{}", "{}", "{}")'

    try:
        insert_db(s, (data['name'], data['email'], data['password'], data['grade']))
        return jsonify({"message": "student added successfully", "assigned_id": cur.lastrowid}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    app.run(debug=True)