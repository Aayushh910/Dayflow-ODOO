# Dayflow HRMS - Quick Start Guide

## 🚀 Get Started in 3 Minutes

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
python app.py
```

### Step 3: Access the Application
Open your browser and go to: `http://localhost:5000`

### Default Admin Login
- **Email:** `admin@dayflow.com`
- **Password:** `Admin@123`

## 🎯 Quick Demo Flow

### As Employee:
1. Click "Register" on login page
2. Fill in details (Employee ID, Email, Password)
3. Login with your credentials
4. Click "Mark Attendance" → Check In
5. Go to "Leave" → Apply for leave
6. Check "Payroll" to view salary

### As Admin:
1. Login with admin credentials
2. Go to "Employees" → View all employees
3. Go to "Attendance" → View today's attendance
4. Go to "Leave" → Approve pending leaves
5. Go to "Payroll" → Create/update payroll

## ✅ All Features Working

- ✅ User Registration & Login
- ✅ Employee Dashboard
- ✅ Admin Dashboard
- ✅ Attendance Check-in/Check-out
- ✅ Leave Application & Approval
- ✅ Payroll Management
- ✅ Profile Management

## 📝 Notes

- Database is automatically created on first run
- All data persists in `database/dayflow.db`
- To reset: Delete `database/dayflow.db` and restart

## 🆘 Troubleshooting

**Port already in use?**
- Change port in `app.py` line 63: `app.run(port=5001)`

**Import errors?**
- Make sure you're in the project directory
- Activate virtual environment: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Mac/Linux)

**Database errors?**
- Delete `database/dayflow.db` and restart the app

---

**Ready to demo! 🎉**

