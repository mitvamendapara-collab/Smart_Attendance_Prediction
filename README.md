# Smart Attendance Prediction System

## 1. Project Introduction
The Smart Attendance Prediction System is a web-based application developed using Python, Streamlit, and MySQL. It helps manage student attendance, calculate attendance percentages, generate reports, and estimate future attendance using a basic Machine Learning approach.

## 2. Project Objectives
- Manage student records.
- Manage semester-wise subjects.
- Mark and update student attendance.
- Calculate subject-wise and overall attendance.
- Estimate future attendance.
- Identify attendance risk levels.
- Generate and download attendance reports in CSV format.

## 3. Project Users
1. Admin
2. Teacher
3. Student

## 4. Technologies Used
- Python
- Streamlit
- MySQL
- MySQL Connector
- Machine Learning (Linear Regression approach)
- CSV Module
- Visual Studio Code
- XAMPP

## 5. Main Modules
1. User Login System
2. Admin Dashboard
3. Teacher Dashboard
4. Student Dashboard
5. Student Management
6. Subject Management
7. Attendance Management
8. Attendance Reports
9. AI Attendance Prediction
10. CSV Report Generator

## 6. Attendance Management
The system manages both subject-wise and overall attendance.

- Mark student attendance as Present or Absent.
- Update attendance records.
- Maintain subject-wise attendance.
- Calculate overall attendance percentage.
- View attendance history.

## 7. Student Information
- Student ID
- Student Name
- Roll Number
- Course
- Semester
- Email Address

## 8. User Roles and Permissions

### Admin
- Login to the system.
- Access the Admin Dashboard.
- Manage student details.
- Manage semester-wise subjects.
- Mark and update attendance.
- View attendance records.
- Access attendance reports.
- View saved prediction history.

### Teacher
- Login to the system.
- Access the Teacher Dashboard.
- Mark and update student attendance.
- View previous attendance records.

### Student
- Login to the system.
- View personal attendance details.
- Check subject-wise attendance.
- Check overall attendance.
- View attendance history.
- View AI-based attendance prediction.
- Check attendance risk level.

## 9. Course and Semester Details
- Course: Bachelor of Computer Applications (BCA)
- Supported Semesters: Semester 1 to Semester 6.
- Students are managed semester-wise.
- Attendance is maintained subject-wise and overall.

## 10. Semester-wise Subject Management
- Each semester has different subjects.
- Admin can manage subjects semester-wise.
- Attendance is recorded separately for each subject.
- Students can view attendance according to their semester and subjects.

## 11. AI Attendance Prediction
- Uses attendance records to estimate future attendance.
- Estimates attendance for the next five classes.
- Displays current and predicted attendance percentages.
- Identifies Low, Medium, and High attendance risk.
- Shows the 75% attendance target and required classes.

## 12. Attendance Reports
- Overall attendance report.
- Subject-wise attendance report.
- Student-wise attendance report.
- Semester-wise report filtering.
- Download attendance reports in CSV format.

## 13. Division Management
- The system does not include division management.
- Students are managed semester-wise.
- Each semester has different subjects.

## 14. Project Execution

Run the following command in the project folder:

```bash
python -m streamlit run main.py
```