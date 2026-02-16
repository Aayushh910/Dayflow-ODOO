# Dayflow HRMS

**Every workday, perfectly aligned.**

A comprehensive Human Resource Management System (HRMS) built with Flask, featuring role-based access control, attendance tracking, leave management, and payroll administration.

## 🎯 Project Overview

Dayflow HRMS is a full-stack web application designed for hackathons, featuring a clean architecture, modern UI, and complete functionality for managing employees, attendance, leave requests, and payroll.

## ✨ Features

### Employee Features
- ✅ User authentication (Login/Register)
- ✅ Personal dashboard with statistics
- ✅ Profile management (limited editing)
- ✅ Attendance tracking (Check-in/Check-out)
- ✅ View attendance history (daily/weekly/monthly)
- ✅ Apply for leave (Paid/Sick/Unpaid)
- ✅ Track leave request status
- ✅ View salary/payroll (read-only)

### Admin/HR Features
- ✅ Admin dashboard with company-wide statistics
- ✅ View and manage all employees
- ✅ Edit full employee profiles
- ✅ View and manage attendance for all employees
- ✅ Approve/reject leave requests with comments
- ✅ View and update payroll for all employees
- ✅ Generate payroll reports

## 🛠️ Tech Stack

### Backend
- **Python 3.x**
- **Flask** - Web framework
- **Flask-Login** - Session management
- **Flask-SQLAlchemy** - ORM
- **Werkzeug** - Password hashing
- **SQLite** - Database (easily switchable to MySQL/PostgreSQL)

### Frontend
- **HTML5** - Structure
- **CSS3** - Modern, responsive styling
- **JavaScript (Vanilla)** - AJAX/Fetch API for dynamic interactions
- **Responsive Design** - Mobile-friendly layout

## 📁 Project Structure

```
dayflow_hrms/
│
├── app.py                  # Main application file
├── config.py               # Configuration settings
├── requirements.txt        # Python dependencies
│
├── models/                 # Database models
│   ├── __init__.py
│   ├── user.py            # User/Employee model
│   ├── attendance.py      # Attendance model
│   ├── leave.py           # Leave request model
│   └── payroll.py         # Payroll model
│
├── routes/                 # Route handlers (Blueprints)
│   ├── __init__.py
│   ├── auth.py            # Authentication routes
│   ├── dashboard.py       # Dashboard routes
│   ├── attendance.py      # Attendance routes
│   ├── leave.py           # Leave management routes
│   ├── payroll.py         # Payroll routes
│   └── admin.py           # Admin management routes
│
├── templates/              # Jinja2 templates
│   ├── base.html          # Base template
│   ├── auth/
│   │   ├── login.html
│   │   └── register.html
│   ├── employee/
│   │   ├── dashboard.html
│   │   ├── profile.html
│   │   ├── attendance.html
│   │   ├── leave.html
│   │   └── payroll.html
│   └── admin/
│       ├── dashboard.html
│       ├── employees.html
│       ├── attendance.html
│       ├── leave_approvals.html
│       └── payroll.html
│
├── static/                 # Static files
│   ├── css/
│   │   └── style.css      # Main stylesheet
│   └── js/
│       └── main.js        # Utility functions
│
└── database/               # Database storage
    └── dayflow.db         # SQLite database (auto-generated)
```

## 🚀 Setup Instructions

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Installation Steps

1. **Clone or download the project**
   ```bash
   cd dayflow_hrms
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment**
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Access the application**
   - Open your browser and navigate to: `http://localhost:5000`

### Default Admin Credentials
On first run, a default admin user is automatically created:
- **Email:** `admin@dayflow.com`
- **Password:** `Admin@123`

**⚠️ Important:** Change the admin password after first login!

## 👥 User Flows

### Employee Flow

1. **Registration**
   - Visit `/register`
   - Fill in Employee ID, Email, Password, and select Role
   - Password must be at least 8 characters with uppercase, lowercase, and number

2. **Login**
   - Visit `/login`
   - Enter email and password
   - Redirected to employee dashboard

3. **Dashboard**
   - View today's attendance status
   - See monthly attendance statistics
   - Check pending leave requests
   - View current month salary

4. **Attendance**
   - Click "Check In" when arriving
   - Click "Check Out" when leaving
   - View attendance history (last 7 days, this month, or all time)

5. **Leave Management**
   - Select leave type (Paid/Sick/Unpaid)
   - Choose start and end dates
   - Add reason/remarks
   - Track approval status

6. **Payroll**
   - View salary history (read-only)
   - See monthly breakdown of base salary, allowances, deductions, etc.

### Admin Flow

1. **Login**
   - Use admin credentials
   - Redirected to admin dashboard

2. **Dashboard**
   - View total employees
   - See today's attendance statistics
   - Check pending leave requests
   - Monitor payroll status

3. **Employee Management**
   - View all employees
   - Edit employee profiles (all fields)
   - Update employee information

4. **Attendance Management**
   - Select date to view attendance
   - View all employees' attendance for selected date
   - Edit attendance status and add notes

5. **Leave Approvals**
   - View all leave requests
   - Filter by status (Pending/Approved/Rejected)
   - Approve or reject requests
   - Add comments on decisions

6. **Payroll Management**
   - Create/update payroll for employees
   - Set base salary, allowances, deductions, bonus, tax
   - Update payment status (Pending/Paid)
   - View payroll history

## 🔌 API Endpoints

### Authentication
- `POST /register` - Register new user
- `POST /login` - User login
- `GET /logout` - User logout

### Employee Endpoints

#### Attendance
- `POST /employee/attendance/check-in` - Check in
- `POST /employee/attendance/check-out` - Check out
- `GET /employee/attendance/history?period={week|month|all}` - Get attendance history

#### Leave
- `POST /employee/leave/apply` - Apply for leave
- `GET /employee/leave/history` - Get leave history

#### Payroll
- `GET /employee/payroll/history` - Get payroll history

#### Profile
- `POST /employee/profile/update` - Update profile (limited fields)

### Admin Endpoints

#### Employees
- `GET /admin/employees/all` - Get all employees
- `GET /admin/employees/<id>` - Get employee details
- `POST /admin/employees/<id>/update` - Update employee

#### Attendance
- `GET /admin/attendance/all?date={date}&user_id={id}` - Get all attendance
- `POST /admin/attendance/update` - Update attendance

#### Leave
- `GET /admin/leave/all?status={all|pending|approved|rejected}` - Get all leaves
- `POST /admin/leave/approve` - Approve/reject leave

#### Payroll
- `GET /admin/payroll/all?user_id={id}&month={m}&year={y}` - Get all payrolls
- `POST /admin/payroll/create` - Create/update payroll
- `POST /admin/payroll/update-status` - Update payment status

**All API endpoints return JSON responses.**

## 🗄️ Database Schema

### Users Table
- `id` (Primary Key)
- `employee_id` (Unique)
- `email` (Unique)
- `password_hash`
- `role` (employee/admin)
- Personal info: `first_name`, `last_name`, `phone`, `address`, `date_of_birth`
- Job info: `department`, `position`, `hire_date`, `employment_type`
- `is_active`, `created_at`, `updated_at`

### Attendances Table
- `id` (Primary Key)
- `user_id` (Foreign Key → Users)
- `date`
- `check_in_time`
- `check_out_time`
- `status` (present/absent/half-day/leave)
- `hours_worked`
- `notes`
- `created_at`, `updated_at`
- Unique constraint: (user_id, date)

### Leaves Table
- `id` (Primary Key)
- `user_id` (Foreign Key → Users)
- `leave_type` (Paid/Sick/Unpaid)
- `start_date`, `end_date`
- `days_requested`
- `reason`
- `status` (pending/approved/rejected)
- `admin_comment`
- `reviewed_by`, `reviewed_at`
- `created_at`, `updated_at`

### Payrolls Table
- `id` (Primary Key)
- `user_id` (Foreign Key → Users)
- `base_salary`, `allowances`, `deductions`, `bonus`, `tax`
- `net_salary`
- `month`, `year`
- `payment_date`
- `status` (pending/paid)
- `notes`
- `created_at`, `updated_at`
- Unique constraint: (user_id, month, year)

## 🔐 Security Features

- Password hashing using Werkzeug
- Session-based authentication
- Role-based access control (RBAC)
- Input validation (frontend & backend)
- SQL injection protection (SQLAlchemy ORM)
- CSRF protection ready (can be added with Flask-WTF)

## 🎨 UI Features

- **Clean Dashboard Cards** - Gradient backgrounds, clear statistics
- **Status Color Coding:**
  - 🟢 Green - Approved/Present/Paid
  - 🟡 Yellow - Pending/Half-Day
  - 🔴 Red - Rejected/Absent
- **Responsive Design** - Works on desktop, tablet, and mobile
- **Modal Dialogs** - For editing and forms
- **Flash Messages** - User feedback for actions
- **Data Tables** - Sortable, filterable attendance and payroll views

## 🧪 Testing

To test the application:

1. **Create Test Users:**
   - Register as an employee
   - Use admin credentials to log in as admin

2. **Test Attendance:**
   - Check in as employee
   - Check out as employee
   - View attendance history
   - Admin: View and edit attendance

3. **Test Leave Management:**
   - Apply for leave as employee
   - Admin: View and approve/reject leave

4. **Test Payroll:**
   - Admin: Create payroll for employee
   - Employee: View payroll history

## 🔄 Switching to MySQL/PostgreSQL

To switch from SQLite to MySQL or PostgreSQL:

1. **Update `config.py`:**
   ```python
   # MySQL Example
   SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://user:password@localhost/dayflow'
   
   # PostgreSQL Example
   SQLALCHEMY_DATABASE_URI = 'postgresql://user:password@localhost/dayflow'
   ```

2. **Install appropriate driver:**
   ```bash
   pip install pymysql  # For MySQL
   pip install psycopg2  # For PostgreSQL
   ```

3. **Update `requirements.txt`** with the driver

## 📝 Notes for Hackathon Demo

1. **Demo Flow:**
   - Start with employee registration
   - Show employee dashboard and features
   - Switch to admin account
   - Demonstrate admin capabilities

2. **Key Points to Highlight:**
   - Role-based access control
   - Real-time attendance tracking
   - Leave approval workflow
   - Payroll management system
   - Clean, modern UI
   - RESTful API structure

3. **Pre-populate Data (Optional):**
   - Create sample employees
   - Add sample attendance records
   - Create sample leave requests
   - Set up sample payroll data

## 🐛 Troubleshooting

### Database Issues
- If database doesn't exist, it will be auto-created on first run
- Delete `database/dayflow.db` to reset database

### Import Errors
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.7+)

### Port Already in Use
- Change port in `app.py`: `app.run(port=5001)`

## 📄 License

This project is created for hackathon purposes.

## 👨‍💻 Development

### Adding New Features

1. **New Model:**
   - Create in `models/` directory
   - Import `db` from `models.user`

2. **New Route:**
   - Create blueprint in `routes/` directory
   - Register in `app.py`

3. **New Template:**
   - Extend `base.html`
   - Add to appropriate directory

## 🤝 Contributing

This is a hackathon project. For improvements:
1. Fork the repository
2. Create a feature branch
3. Commit changes
4. Submit a pull request

## 📧 Contact

For questions or issues related to this hackathon project, please contact the development team.

---

**Built with ❤️ for Hackathon 2024**

*Dayflow - Every workday, perfectly aligned.*

