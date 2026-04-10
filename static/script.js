document.addEventListener('DOMContentLoaded', () => {

    const authContainer = document.getElementById('auth-container');
    const appContainer = document.getElementById('app-container');
    const loginForm = document.getElementById('login-form');
    const logoutBtn = document.getElementById('logout-btn');
    const welcomeText = document.getElementById('welcome-text');
    const roleBadge = document.getElementById('role-badge');
    const empView = document.getElementById('employee-view');
    const stuView = document.getElementById('student-view');

    // DOM Forms & Buttons
    const empIssueForm = document.getElementById('emp-issue-form');
    const empReturnForm = document.getElementById('emp-return-form');
    const addBookForm = document.getElementById('add-book-form');
    const delBookForm = document.getElementById('del-book-form');
    const addUserForm = document.getElementById('add-user-form');
    
    const stuIssueForm = document.getElementById('stu-issue-form');
    const stuReturnForm = document.getElementById('stu-return-form');

    const btnRefreshStock = document.getElementById('refresh-stock');
    const btnRefreshUsers = document.getElementById('refresh-users');
    const btnRefreshTrans = document.getElementById('refresh-trans');
    const btnRefreshStudent = document.getElementById('refresh-student');
    const btnNativeExcel = document.getElementById('native-excel-btn');
    const toastContainer = document.getElementById('toast-container');

    checkSession();

    // AUTH
    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const username = document.getElementById('login-user').value.trim();
        const password = document.getElementById('login-pass').value.trim();
        const res = await fetch('/api/login', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({username, password})
        });
        const data = await res.json();
        if (data.success) { showToast(`Welcome back, ${data.user.username}!`, 'success'); checkSession(); } 
        else { showToast(data.message, 'error'); }
    });

    logoutBtn.addEventListener('click', async () => {
        await fetch('/api/logout', {method: 'POST'});
        authContainer.style.display = 'flex';
        appContainer.style.display = 'none';
    });

    async function checkSession() {
        const res = await fetch('/api/session');
        const data = await res.json();
        if (data.logged_in) {
            authContainer.style.display = 'none';
            appContainer.style.display = 'flex';
            welcomeText.innerText = `Welcome, ${data.username}`;
            
            if (data.role === 'employee') {
                roleBadge.innerText = 'Staff Dashboard';
                roleBadge.className = 'status-badge status-Available'; 
                empView.style.display = 'flex';
                stuView.style.display = 'none';
                fetchAllData();
            } else {
                roleBadge.innerText = 'Student Dashboard';
                roleBadge.className = 'status-badge status-Issued'; 
                empView.style.display = 'none';
                stuView.style.display = 'grid';
                fetchStudentBooks();
            }
        } else {
            authContainer.style.display = 'flex';
            appContainer.style.display = 'none';
        }
    }

    // EMP VIEW ACTIONS
    btnNativeExcel.addEventListener('click', () => apiCall('/api/open_excel', {}));
    
    function fetchAllData() { fetchLibraryStock(); fetchUsers(); fetchTransactions(); }
    btnRefreshStock.addEventListener('click', fetchLibraryStock);
    btnRefreshUsers.addEventListener('click', fetchUsers);
    btnRefreshTrans.addEventListener('click', fetchTransactions);
    
    empIssueForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const bookId = document.getElementById('emp-issue-book-id').value.trim();
        const username = document.getElementById('emp-issue-user-name').value.trim();
        await apiCall('/api/issue', { book_id: bookId, username });
        empIssueForm.reset(); fetchAllData();
    });
    empReturnForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        await apiCall('/api/return', { trans_id: document.getElementById('emp-return-trans-id').value.trim() });
        empReturnForm.reset(); fetchAllData();
    });

    addBookForm.addEventListener('submit', async(e) => {
        e.preventDefault();
        await apiCall('/api/add_book', {
            book_id: document.getElementById('n-book-id').value,
            title: document.getElementById('n-book-title').value,
            author: document.getElementById('n-book-auth').value,
            total: document.getElementById('n-book-qty').value
        });
        addBookForm.reset(); fetchAllData();
    });
    delBookForm.addEventListener('submit', async(e) => {
        e.preventDefault();
        await apiCall('/api/delete_book', { book_id: document.getElementById('d-book-id').value });
        delBookForm.reset(); fetchAllData();
    });

    addUserForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        await apiCall('/api/add_user', {
            role: document.getElementById('new-user-role').value,
            username: document.getElementById('new-username').value.trim(),
            password: document.getElementById('new-password').value.trim(),
            prn: document.getElementById('new-prn').value.trim(),
            dept: document.getElementById('new-dept').value.trim(),
            school: document.getElementById('new-school').value.trim(),
            panel: document.getElementById('new-panel').value.trim()
        });
        addUserForm.reset(); fetchUsers();
    });

    // EMP FETCHERS
    async function fetchLibraryStock() {
        const res = await fetch('/api/books');
        const data = await res.json();
        const tBody = document.getElementById('stock-body'); tBody.innerHTML = '';
        data.books.forEach((b) => {
            let status = b.available > 0 ? "In Stock" : "Empty";
            let sClass = b.available > 0 ? "status-Available" : "status-Issued";
            tBody.innerHTML += `<tr><td><strong>${b.book_id}</strong></td><td>${b.title}</td><td>${b.author}</td><td>${b.total}</td><td><strong style="color:var(--acc-secondary)">${b.available}</strong></td><td><span class="status-badge ${sClass}">${status}</span></td></tr>`;
        });
    }
    async function fetchUsers() {
        const res = await fetch('/api/users');
        const data = await res.json();
        const tBody = document.getElementById('users-body'); tBody.innerHTML = '';
        data.users.forEach((u) => {
            const displayBooks = u.books_held !== "None" ? `<span style="color:var(--acc-secondary);font-weight:bold">${u.books_held}</span>` : 'None';
            tBody.innerHTML += `<tr><td><strong>${u.prn}</strong> (${u.username})</td><td style="text-transform:capitalize">${u.role}</td><td>${u.dept}</td><td>${u.school} | ${u.panel}</td><td>${displayBooks}</td></tr>`;
        });
    }
    async function fetchTransactions() {
        const res = await fetch('/api/transactions');
        const data = await res.json();
        const tBody = document.getElementById('trans-body'); tBody.innerHTML = '';
        data.transactions.forEach((t) => {
            let sClass = t.status === "Issued" ? "status-Issued" : "status-Available";
            tBody.innerHTML += `<tr><td>${t.trans_id}</td><td><strong>${t.book_id}</strong> - ${t.title}</td><td>${t.username}</td><td>${t.issue_date}</td><td>${t.due_date}</td><td><span class="status-badge ${sClass}">${t.status}</span></td></tr>`;
        });
    }

    // STUDENT LOGIC
    btnRefreshStudent.addEventListener('click', fetchStudentBooks);
    stuIssueForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        await apiCall('/api/issue', { book_id: document.getElementById('stu-issue-book-id').value.trim() });
        stuIssueForm.reset(); fetchStudentBooks();
    });
    stuReturnForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        await apiCall('/api/return', { book_id: document.getElementById('stu-return-book-id').value.trim() });
        stuReturnForm.reset(); fetchStudentBooks();
    });

    async function fetchStudentBooks() {
        const res = await fetch('/api/student/books');
        const data = await res.json();
        const tBody = document.getElementById('my-books-body'); tBody.innerHTML = '';
        if(data.transactions.length === 0) { tBody.innerHTML = '<tr><td colspan="5">No active books.</td></tr>'; return; }
        
        data.transactions.forEach((t) => {
            let rem = t.days_left < 0 ? `<span style="color:#e74c3c;font-weight:bold">OVERDUE (${Math.abs(t.days_left)}d)</span>` : 
                      t.days_left <= 3 ? `<span style="color:#f39c12;font-weight:bold">DUE SOON (${t.days_left}d)</span>` : 
                      `<span style="color:#2ecc71;">${t.days_left} days</span>`;
            tBody.innerHTML += `<tr><td>${t.trans_id}</td><td><strong>${t.title}</strong></td><td>${t.issue_date}</td><td><strong>${t.due_date}</strong></td><td>${rem}</td></tr>`;
        });
    }

    // UTILS
    async function apiCall(endpoint, bodyData) {
        try {
            const res = await fetch(endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(bodyData) });
            const data = await res.json();
            if (data.success) { showToast(data.message, 'success'); } else { showToast(data.message, 'error'); }
        } catch(err) { showToast('Network error or server unreachable.', 'error'); }
    }
    function showToast(msg, type='success') {
        const t = document.createElement('div'); t.className = `toast ${type}`;
        t.innerHTML = `<span>${msg}</span>`; toastContainer.appendChild(t);
        setTimeout(() => t.classList.add('show'), 10);
        setTimeout(() => { t.classList.remove('show'); setTimeout(() => t.remove(), 400); }, 4000);
    }
});
