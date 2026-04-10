from flask import Flask, render_template, request, jsonify, session
from library_manager import LibraryManager, LibraryError
import os

app = Flask(__name__)
app.secret_key = "super_secure_library_token"

lib = LibraryManager("library_db_v4.xlsx")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    try:
        user = lib.login(data['username'], data['password'])
        session['username'] = user['username']
        session['role'] = user['role']
        return jsonify({"success": True, "user": user})
    except LibraryError as e:
        return jsonify({"success": False, "message": str(e)})

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({"success": True})

@app.route('/api/session', methods=['GET'])
def check_session():
    if 'username' in session:
        return jsonify({"logged_in": True, "username": session['username'], "role": session['role']})
    return jsonify({"logged_in": False})

@app.route('/api/users', methods=['GET'])
def get_users():
    if session.get('role') != 'employee': return jsonify({"success": False, "message": "Unauthorized"}), 403
    return jsonify({"success": True, "users": lib.get_users()})

@app.route('/api/add_user', methods=['POST'])
def add_user():
    if session.get('role') != 'employee': return jsonify({"success": False, "message": "Unauthorized"}), 403
    data = request.json
    try:
        lib.add_user(data['username'], data['password'], data['role'], data['prn'], data['dept'], data['school'], data['panel'])
        return jsonify({"success": True, "message": "User added successfully!"})
    except LibraryError as e:
        return jsonify({"success": False, "message": str(e)})

@app.route('/api/books', methods=['GET'])
def get_books():
    return jsonify({"success": True, "books": lib.get_books()})

@app.route('/api/add_book', methods=['POST'])
def add_book():
    if session.get('role') != 'employee': return jsonify({"success": False}), 403
    data = request.json
    try:
        lib.add_book(data['book_id'], data['title'], data['author'], data['total'])
        return jsonify({"success": True, "message": "Book Added!"})
    except LibraryError as e:
        return jsonify({"success": False, "message": str(e)})

@app.route('/api/delete_book', methods=['POST'])
def delete_book():
    if session.get('role') != 'employee': return jsonify({"success": False}), 403
    data = request.json
    try:
        lib.delete_book(data['book_id'])
        return jsonify({"success": True, "message": "Book Deleted!"})
    except LibraryError as e:
        return jsonify({"success": False, "message": str(e)})

@app.route('/api/transactions', methods=['GET'])
def get_transactions():
    if session.get('role') != 'employee': return jsonify({"success": False}), 403
    # Passing None returns all entire transactions including history
    return jsonify({"success": True, "transactions": lib.get_student_books(None)})

@app.route('/api/student/books', methods=['GET'])
def get_student_books():
    if 'username' not in session: return jsonify({"success": False}), 401
    return jsonify({"success": True, "transactions": lib.get_student_books(session['username'])})

@app.route('/api/issue', methods=['POST'])
def issue_book():
    if 'username' not in session: return jsonify({"success": False}), 401
    data = request.json
    issue_to = session['username'] if session.get('role') == 'student' else data.get('username')
    try:
        lib.issue_book(data['book_id'], issue_to)
        return jsonify({"success": True, "message": "Book issued successfully!"})
    except LibraryError as e:
        return jsonify({"success": False, "message": str(e)})

@app.route('/api/return', methods=['POST'])
def return_book():
    if 'username' not in session: return jsonify({"success": False}), 401
    data = request.json
    try:
        if session.get('role') == 'student':
            lib.return_book(data['book_id'], identifier_type="book_id")
        else:
            trans_id = data.get('trans_id')
            if not trans_id:
                lib.return_book(data['book_id'], identifier_type="book_id")
            else:
                lib.return_book(trans_id, identifier_type="trans_id")
        return jsonify({"success": True, "message": "Book returned successfully!"})
    except LibraryError as e:
        return jsonify({"success": False, "message": str(e)})

@app.route('/api/open_excel', methods=['POST'])
def open_excel():
    if session.get('role') != 'employee': return jsonify({"success": False}), 403
    try:
        os.startfile(os.path.abspath(lib.excel_file))
        return jsonify({"success": True, "message": "Excel opened!"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Couldn't launch Excel auto pop-up: {str(e)}"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
