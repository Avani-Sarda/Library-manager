import os
import openpyxl
from openpyxl import Workbook
import datetime

class LibraryError(Exception):
    pass

class LibraryManager:
    def __init__(self, excel_file="library_db_v4.xlsx"):
        self.excel_file = excel_file
        self.setup()

    def setup(self):
        try:
            if not os.path.exists(self.excel_file):
                wb = Workbook()
                ws_books = wb.active
                ws_books.title = "Books"
                ws_books.append(["Book ID", "Title", "Author", "Total Stock", "Available"])
                dummy_books = [
                    ["101", "The Great Gatsby", "F. Scott Fitzgerald", 5, 5],
                    ["102", "1984", "George Orwell", 3, 3],
                    ["103", "To Kill a Mockingbird", "Harper Lee", 4, 4],
                    ["104", "Digital Fortress", "Dan Brown", 2, 2],
                ]
                for b in dummy_books: ws_books.append(b)

                ws_users = wb.create_sheet(title="Users")
                ws_users.append(["Username", "Password", "Role", "PRN", "Department", "School", "Panel"])
                dummy_users = [
                    ["admin", "admin123", "employee", "-", "Library Admin", "-", "Main Panel"],
                    ["student1", "pass", "student", "PRN1001", "Computer Engineering", "School of Engineering", "Panel A"],
                    ["student2", "pass", "student", "PRN1002", "Mechanical", "School of Engineering", "Panel B"]
                ]
                for u in dummy_users: ws_users.append(u)

                ws_trans = wb.create_sheet(title="Transactions")
                ws_trans.append(["Trans ID", "Book ID", "Username", "Issue Date", "Due Date", "Status"])
                
                wb.save(self.excel_file)
        except Exception as e:
            raise LibraryError(f"Database Initialization Error: {e}")

    def login(self, username, password):
        wb = openpyxl.load_workbook(self.excel_file)
        ws = wb["Users"]
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] == username and str(row[1]) == str(password):
                return {"username": row[0], "role": row[2], "prn": row[3], "dept": row[4]}
        raise LibraryError("Invalid username or password.")

    def add_user(self, username, password, role, prn, dept, school, panel):
        wb = openpyxl.load_workbook(self.excel_file)
        ws = wb["Users"]
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] == username:
                raise LibraryError("Username already exists!")
        ws.append([username, password, role, prn, dept, school, panel])
        wb.save(self.excel_file)

    def get_users(self):
        wb = openpyxl.load_workbook(self.excel_file)
        ws = wb["Users"]
        users = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0]:
                issued_books = self.get_student_books(row[0])
                # create string of titles currently held
                titles = [b['title'] for b in issued_books if b['days_left'] is not None]  # Excludes returned
                books_held = ", ".join(titles) if titles else "None"
                
                users.append({
                    "username": row[0],
                    "role": row[2],
                    "prn": row[3],
                    "dept": row[4],
                    "school": row[5],
                    "panel": row[6],
                    "books_held": books_held
                })
        return users

    def add_book(self, book_id, title, author, total):
        wb = openpyxl.load_workbook(self.excel_file)
        ws = wb["Books"]
        for row in ws.iter_rows(min_row=2, values_only=True):
            if str(row[0]) == str(book_id):
                raise LibraryError("Book ID already exists!")
        ws.append([book_id, title, author, int(total), int(total)])
        wb.save(self.excel_file)

    def delete_book(self, book_id):
        wb = openpyxl.load_workbook(self.excel_file)
        ws = wb["Books"]
        found = False
        for idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            if str(row[0]) == str(book_id):
                ws.delete_rows(idx)
                found = True
                break
        if not found:
            raise LibraryError("Book ID not found.")
        wb.save(self.excel_file)

    def get_books(self):
        wb = openpyxl.load_workbook(self.excel_file)
        ws = wb["Books"]
        books = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0]:
                books.append({
                    "book_id": str(row[0]),
                    "title": row[1],
                    "author": row[2],
                    "total": row[3],
                    "available": row[4]
                })
        return books

    def get_student_books(self, username=None):
        wb = openpyxl.load_workbook(self.excel_file)
        ws_books = wb["Books"]
        book_titles = {}
        for row in ws_books.iter_rows(min_row=2, values_only=True):
            if row[0]: book_titles[str(row[0])] = row[1]

        ws_trans = wb["Transactions"]
        issued = []
        for row in ws_trans.iter_rows(min_row=2, values_only=True):
            if row[0] is None: continue
            
            # If username is None, fetch ALL transactions. Otherwise, filter by user.
            if username and str(row[2]) != str(username): continue
            
            due_date_str = row[4]
            due_date = datetime.datetime.strptime(due_date_str, '%Y-%m-%d')
            
            # Only assign days left if currently issued
            days_left = None
            if row[5] == "Issued":
                days_left = (due_date - datetime.datetime.now()).days
            
            issued.append({
                "trans_id": str(row[0]),
                "book_id": str(row[1]),
                "title": book_titles.get(str(row[1]), "Unknown Title"),
                "username": str(row[2]),
                "issue_date": row[3],
                "due_date": due_date_str,
                "days_left": days_left,
                "status": row[5]
            })
        
        # We only want to sort or filter based on context
        if username:
            # specifically for student dashboard, only return legally issued stuff actively assigned to them
            return [x for x in issued if x["status"] == "Issued"]
            
        return issued # all transactions

    def issue_book(self, book_id, username):
        wb = openpyxl.load_workbook(self.excel_file)
        ws_books = wb["Books"]
        ws_trans = wb["Transactions"]
        ws_users = wb["Users"]
        
        user_valid = False
        for r in ws_users.iter_rows(min_row=2, values_only=True):
            if r[0] == username:
                user_valid = True
                break
        if not user_valid:
            raise LibraryError("User not found.")

        book_found = False
        book_row_idx = None
        available_stock = 0
        
        for idx, row in enumerate(ws_books.iter_rows(min_row=2, values_only=True), start=2):
            if str(row[0]) == str(book_id):
                book_found = True
                available_stock = int(row[4])
                book_row_idx = idx
                break
                
        if not book_found: raise LibraryError("Book not found.")
        if available_stock <= 0: raise LibraryError("Sorry! Out of stock.")
        
        ws_books.cell(row=book_row_idx, column=5, value=available_stock - 1)
        
        issue_date = datetime.datetime.now()
        due_date = issue_date + datetime.timedelta(days=14)
        trans_id = f"TRX-{int(issue_date.timestamp())}"
        
        ws_trans.append([
            trans_id, book_id, username,
            issue_date.strftime('%Y-%m-%d'),
            due_date.strftime('%Y-%m-%d'),
            "Issued"
        ])
        wb.save(self.excel_file)

    def return_book(self, book_id_or_trans, identifier_type="trans_id"):
        wb = openpyxl.load_workbook(self.excel_file)
        ws_books = wb["Books"]
        ws_trans = wb["Transactions"]
        
        trans_found = False
        book_id = None
        
        for idx, row in enumerate(ws_trans.iter_rows(min_row=2, values_only=True), start=2):
            match_condition = False
            if identifier_type == "trans_id":
                match_condition = (str(row[0]) == str(book_id_or_trans))
            else:
                match_condition = (str(row[1]) == str(book_id_or_trans))

            if match_condition and row[5] == "Issued":
                trans_found = True
                book_id = str(row[1])
                ws_trans.cell(row=idx, column=6, value="Returned")
                break
                
        if not trans_found:
            raise LibraryError("Book/Transaction not found or already returned.")
            
        for idx, row in enumerate(ws_books.iter_rows(min_row=2, values_only=True), start=2):
            if str(row[0]) == str(book_id):
                ws_books.cell(row=idx, column=5, value=row[4] + 1)
                break
        wb.save(self.excel_file)
