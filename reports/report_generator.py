
import csv
from io import StringIO


def calculate_attendance_percentage(present_count, total_classes):
    """Calculate attendance percentage safely."""

    present_count = float(present_count or 0)
    total_classes = float(total_classes or 0)

    if total_classes <= 0:
        return 0.0

    percentage = (present_count / total_classes) * 100

    return float(round(percentage, 2))


def generate_attendance_csv(records):
    """Generate CSV file for attendance records."""

    output = StringIO()
    output.write("\ufeff")

    writer = csv.writer(output)

    writer.writerow([
        "Student Name",
        "Roll Number",
        "Subject",
        "Semester",
        "Attendance Date",
        "Status"
    ])

    for record in records:

        writer.writerow([
            record.get("student_name", ""),
            record.get("roll_number", ""),
            record.get("subject_name", ""),
            record.get("semester_name", ""),
            record.get("attendance_date", ""),
            record.get("status", "")
        ])

    return output.getvalue()


def generate_student_summary_csv(records):
    """Generate CSV report for student-wise attendance."""

    output = StringIO()
    output.write("\ufeff")

    writer = csv.writer(output)

    writer.writerow([
        "Student Name",
        "Roll Number",
        "Total Classes",
        "Present",
        "Absent",
        "Attendance Percentage"
    ])

    for record in records:

        total = int(record.get("total_classes") or 0)
        present = int(record.get("present") or 0)
        absent = int(record.get("absent") or 0)

        percentage = calculate_attendance_percentage(
            present,
            total
        )

        writer.writerow([
            record.get("student_name", ""),
            record.get("roll_number", ""),
            total,
            present,
            absent,
            percentage
        ])

    return output.getvalue()
