#include <iostream>
#include <vector>
#include <string>
#include <fstream>
#include <sstream>
#include <exception>

using namespace std;

// -------------------- Custom Exception --------------------
class LibraryException : public exception {
private:
    string message;
public:
    LibraryException(string msg) : message(msg) {}
    const char* what() const throw() {
        return message.c_str();
    }
};

// -------------------- Book Class --------------------
class Book {
private:
    int bookId;
    string title;
    string author;
    bool isAvailable;

public:
    Book(int id, string t, string a, bool avail = true) {
        bookId = id;
        title = t;
        author = a;
        isAvailable = avail;
    }

    int getBookId() const { return bookId; }
    string getTitle() const { return title; }
    string getAuthor() const { return author; }
    bool available() const { return isAvailable; }

    void issueBook() { isAvailable = false; }
    void returnBook() { isAvailable = true; }

    void displayBook() const {
        cout << "ID: " << bookId
             << ", Title: " << title
             << ", Author: " << author
             << ", Available: " << (isAvailable ? "Yes" : "No") << endl;
    }
};

// -------------------- Member Class (Polymorphism & Inheritance) --------------------
class Member {
protected:
    int memberId;
    string name;
    int booksIssued;

public:
    Member(int id, string n, int issued = 0) {
        memberId = id;
        name = n;
        booksIssued = issued;
    }

    virtual ~Member() {}

    int getMemberId() const { return memberId; }
    string getName() const { return name; }
    int getBooksIssued() const { return booksIssued; }

    void issueBook() { booksIssued++; }
    void returnBook() { booksIssued--; }

    virtual int getMaxBooks() const = 0;
    virtual string getType() const = 0;

    virtual void displayMember() const {
        cout << "ID: " << memberId
             << ", Name: " << name
             << ", Type: " << getType()
             << ", Issued: " << booksIssued << "/" << getMaxBooks() << endl;
    }
};

class Student : public Member {
public:
    Student(int id, string n, int issued = 0) : Member(id, n, issued) {}
    int getMaxBooks() const override { return 2; }
    string getType() const override { return "Student"; }
};

class Faculty : public Member {
public:
    Faculty(int id, string n, int issued = 0) : Member(id, n, issued) {}
    int getMaxBooks() const override { return 5; }
    string getType() const override { return "Faculty"; }
};

// -------------------- Transaction Class --------------------
class Transaction {
private:
    int bookId;
    int memberId;
    string date;

public:
    Transaction(int b, int m, string d) {
        bookId = b;
        memberId = m;
        date = d;
    }

    int getBookId() const { return bookId; }
    int getMemberId() const { return memberId; }
    string getDate() const { return date; }

    void displayTransaction() const {
        cout << "Date: " << date << " | Book ID " << bookId
             << " issued to Member ID " << memberId << endl;
    }
};

// -------------------- File & Library Management --------------------
class Library {
private:
    vector<Book> books;
    vector<Member*> members;
    vector<Transaction> transactions;

    const string BOOKS_FILE = "books_data.csv";          
    const string MEMBERS_FILE = "members_data.csv";      
    const string TRANSACTIONS_FILE = "transactions_data.csv";     

public:
    Library() {
        // Load data when the app starts
        loadBooksFromExcel();
        loadMembersFromExcel();
        loadTransactionsFromExcel();
    }

    ~Library() {
        for(auto m : members) delete m;
    }

    // -- File Handling : Loading from CSV to vectors --
    void loadBooksFromExcel() {
        ifstream file(BOOKS_FILE);
        if(!file) return; // File doesn't exist yet, that's fine
        
        string line;
        getline(file, line); // Skip header line
        
        while(getline(file, line)) {
            stringstream ss(line);
            string idStr, title, author, availStr;
            
            getline(ss, idStr, ',');
            getline(ss, title, ',');
            getline(ss, author, ',');
            getline(ss, availStr, ',');
            
            if(idStr.empty()) continue;
            
            try {
                books.push_back(Book(stoi(idStr), title, author, (availStr == "Yes")));
            } catch(...) {}
        }
    }

    void loadMembersFromExcel() {
        ifstream file(MEMBERS_FILE);
        if(!file) return; 
        
        string line;
        getline(file, line); 
        
        while(getline(file, line)) {
            stringstream ss(line);
            string idStr, name, type, issuedStr;
            
            getline(ss, idStr, ',');
            getline(ss, name, ',');
            getline(ss, type, ',');
            getline(ss, issuedStr, ',');
            
            if(idStr.empty()) continue;
            
            try {
                if(type == "Student") members.push_back(new Student(stoi(idStr), name, stoi(issuedStr)));
                else if(type == "Faculty") members.push_back(new Faculty(stoi(idStr), name, stoi(issuedStr)));
            } catch(...) {} 
        }
    }

    void loadTransactionsFromExcel() {
        ifstream file(TRANSACTIONS_FILE);
        if(!file) return;
        
        string line;
        getline(file, line);
        
        while(getline(file, line)) {
            stringstream ss(line);
            string date, bookIdStr, memberIdStr;
            
            getline(ss, date, ',');
            getline(ss, bookIdStr, ',');
            getline(ss, memberIdStr, ',');
            
            if(bookIdStr.empty()) continue;
            
            try {
                transactions.push_back(Transaction(stoi(bookIdStr), stoi(memberIdStr), date));
            } catch(...) {}
        }
    }

    // -- File Handling : Writing --
    void saveBooksToExcel() {
        ofstream file(BOOKS_FILE);
        if(!file) throw LibraryException("Error opening books.csv file!");
        
        file << "BookID,Title,Author,IsAvailable\n";
        for (const auto& b : books) {
            file << b.getBookId() << "," << b.getTitle() << "," << b.getAuthor() << "," << (b.available() ? "Yes" : "No") << "\n";
        }
    }

    void saveMembersToExcel() {
        ofstream file(MEMBERS_FILE);
        if(!file) throw LibraryException("Error opening members.csv file!");
        
        file << "MemberID,Name,Type,BooksIssued\n";
        for (const auto& m : members) {
            file << m->getMemberId() << "," << m->getName() << "," << m->getType() << "," << m->getBooksIssued() << "\n";
        }
    }

    void saveTransactionsToExcel() {
        ofstream file(TRANSACTIONS_FILE);
        if(!file) throw LibraryException("Error opening transactions.csv file!");
        
        file << "Date,BookID,MemberID\n";
        for (const auto& t : transactions) {
            file << t.getDate() << "," << t.getBookId() << "," << t.getMemberId() << "\n";
        }
    }

    // -- App Logic --
    void addBook(int id, string title, string author) {
        books.push_back(Book(id, title, author));
        saveBooksToExcel(); 
        cout << "Book added and Excel spreadsheet updated!\n";
    }

    void addMember(int id, string name, int type) {
        if(type == 1) members.push_back(new Student(id, name));
        else if (type == 2) members.push_back(new Faculty(id, name));
        else throw LibraryException("Invalid member type selected!");
        
        saveMembersToExcel(); 
        cout << "Member added and Excel spreadsheet updated!\n";
    }

    void issueBook(int bId, int mId) {
        Book* bookPtr = nullptr;
        Member* memberPtr = nullptr;

        for(auto &b : books) {
            if(b.getBookId() == bId) { bookPtr = &b; break; }
        }
        for(auto &m : members) {
            if(m->getMemberId() == mId) { memberPtr = m; break; }
        }

        if(bookPtr == nullptr) throw LibraryException("Book ID not found!");
        if(memberPtr == nullptr) throw LibraryException("Member ID not found!");
        if(!bookPtr->available()) throw LibraryException("Book is already issued out!");
        if(memberPtr->getBooksIssued() >= memberPtr->getMaxBooks()) throw LibraryException("Member has reached their limit!");

        bookPtr->issueBook();
        memberPtr->issueBook();
        transactions.push_back(Transaction(bId, mId, "Today"));

        saveBooksToExcel();
        saveMembersToExcel();
        saveTransactionsToExcel();
        cout << "Book issued successfully! Excel spreadsheets updated.\n";
    }

    void returnBook(int bId) {
        bool bookFound = false;
        for(auto &b : books) {
            if(b.getBookId() == bId) {
                bookFound = true;
                if(b.available()) throw LibraryException("Book was not issued!");

                b.returnBook();
                for(auto &m : members) {
                    if(m->getBooksIssued() > 0) {
                        m->returnBook();
                        break;
                    }
                }
                
                saveBooksToExcel();
                saveMembersToExcel();
                cout << "Book returned successfully! Excel spreadsheets updated.\n";
                break;
            }
        }
        if(!bookFound) throw LibraryException("Book ID not found!");
    }

    void showBooks() const {
        if (books.empty()) cout << "No books in library.\n";
        for(const auto &b : books) b.displayBook();
    }

    void showMembers() const {
        if (members.empty()) cout << "No members in library.\n";
        for(const auto &m : members) m->displayMember();
    }

    void showTransactions() const {
        if (transactions.empty()) cout << "No transactions yet.\n";
        for(const auto &t : transactions) t.displayTransaction();
    }
};

// -------------------- Main --------------------
int main() {
    Library lib;
    int choice;

    do {
        cout << "\n===== Library Management App =====\n";
        cout << "1. Add Book\n2. Add Member\n3. Issue Book\n4. Return Book\n5. Show Books\n6. Show Members\n7. Show Transactions\n8. Exit\n";
        cout << "Enter choice: ";
        
        if (!(cin >> choice)) {
            cin.clear(); 
            cin.ignore(10000, '\n');
            cout << "\n[!] Error: Please enter a valid number.\n";
            continue;
        }

        try {
            switch(choice) {
                case 1: {
                    int id; string title, author;
                    cout << "Enter Book ID: "; cin >> id; cin.ignore();
                    cout << "Enter Title: "; getline(cin, title);
                    cout << "Enter Author: "; getline(cin, author);
                    lib.addBook(id, title, author);
                    break;
                }
                case 2: {
                    int id, type; string name;
                    cout << "Enter Member ID: "; cin >> id; cin.ignore();
                    cout << "Enter Name: "; getline(cin, name);
                    cout << "1. Student  2. Faculty: "; cin >> type;
                    lib.addMember(id, name, type);
                    break;
                }
                case 3: {
                    int bId, mId;
                    cout << "Enter Book ID: "; cin >> bId;
                    cout << "Enter Member ID: "; cin >> mId;
                    lib.issueBook(bId, mId);
                    break;
                }
                case 4: {
                    int bId;
                    cout << "Enter Book ID: "; cin >> bId;
                    lib.returnBook(bId);
                    break;
                }
                case 5: lib.showBooks(); break;
                case 6: lib.showMembers(); break;
                case 7: lib.showTransactions(); break;
                case 8: cout << "Exiting...\n"; break;
                default: cout << "Invalid choice!\n";
            }
        } 
        catch (const LibraryException& e) {
            cout << "\n[!] LIBRARY EXCEPTION: " << e.what() << "\n";
        } 
        catch (const exception& e) {
            cout << "\n[!] SYSTEM ERROR: " << e.what() << "\n";
        }

    } while(choice != 8);

    return 0;
}
