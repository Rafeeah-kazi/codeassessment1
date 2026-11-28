

import os
import tkinter as tk
from tkinter import messagebox, simpledialog

# File location and student records
FILE_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "studentMarks.txt")
students = []


# Load student records from the text file
def load_students():
    global students
    students = []
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            lines = [line.strip() for line in file.readlines() if line.strip()]
        if not lines:
            return
        declared_count = int(lines[0])
        for line in lines[1:]:
            parts = [p.strip() for p in line.split(",")]
            if len(parts) == 6:
                students.append({
                    "code": parts[0],
                    "name": parts[1],
                    "c1": int(parts[2]),
                    "c2": int(parts[3]),
                    "c3": int(parts[4]),
                    "exam": int(parts[5]),
                })
        if len(students) != declared_count:
            messagebox.showwarning(
                "Count Mismatch",
                f"Header declares {declared_count} students, found {len(students)} rows."
            )
    except FileNotFoundError:
        messagebox.showerror("Missing File", "studentMarks.txt was not found.")
    except (ValueError, IndexError):
        messagebox.showerror("Format Error", "Please check the format of studentMarks.txt.")


# Save all student records to the text file
def save_students():
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        file.write(f"{len(students)}\n")
        for s in students:
            file.write(f"{s['code']},{s['name']},{s['c1']},{s['c2']},{s['c3']},{s['exam']}\n")


# Calculate coursework and overall marks
def coursework(s):
    return s["c1"] + s["c2"] + s["c3"]


def total_mark(s):
    return coursework(s) + s["exam"]


# Calculate percentage and grade
def percentage(s):
    return (total_mark(s) / 160) * 100


def get_grade(s):
    pct = percentage(s)
    if pct >= 70:
        return "A"
    if pct >= 60:
        return "B"
    if pct >= 50:
        return "C"
    if pct >= 40:
        return "D"
    return "F"


# Format a student's information for display
def format_record(s):
    return (
        f"Student Name:       {s['name']}\n"
        f"Student Number:     {s['code']}\n"
        f"Coursework Total:   {coursework(s)}/60 (C1:{s['c1']}, C2:{s['c2']}, C3:{s['c3']})\n"
        f"Exam Mark:          {s['exam']}/100\n"
        f"Overall Percentage: {percentage(s):.2f}%\n"
        f"Grade:              {get_grade(s)}\n"
    )


# Display information in the output box
def show_output(text):
    output.config(state="normal")
    output.delete("1.0", tk.END)
    output.insert(tk.END, text)
    output.config(state="disabled")


# Find a student using their name or code
def find_student(query):
    q = query.strip().lower()
    for s in students:
        if s["code"].lower() == q or s["name"].lower() == q:
            return s
    return None


# Display all student records and class average
def view_all():
    if not students:
        show_output("No student records available.")
        return
    lines = ["ALL STUDENT RECORDS", "=" * 48, ""]
    for s in students:
        lines.append(format_record(s))
        lines.append("-" * 48)
    avg = sum(percentage(s) for s in students) / len(students)
    lines.extend([
        "",
        "CLASS SUMMARY",
        "=" * 48,
        f"Number of Students:       {len(students)}",
        f"Class Average Percentage: {avg:.2f}%",
    ])
    show_output("\n".join(lines))


# Display an individual student's record
def view_individual():
    query = simpledialog.askstring("2. Individual Record", "Enter student name or code:")
    if not query:
        return
    student = find_student(query)
    if not student:
        messagebox.showinfo("Not Found", f"No student matching '{query}'.")
        return
    show_output(f"INDIVIDUAL STUDENT RECORD\n{'=' * 48}\n\n{format_record(student)}")


# Find and display the student with the highest mark
def show_highest():
    if not students:
        return
    best = max(students, key=total_mark)
    show_output(f"HIGHEST TOTAL SCORE\n{'=' * 48}\n\n{format_record(best)}")


# Find and display the student with the lowest mark
def show_lowest():
    if not students:
        return
    lowest = min(students, key=total_mark)
    show_output(f"LOWEST TOTAL SCORE\n{'=' * 48}\n\n{format_record(lowest)}")


# Sort student records by total marks
def sort_records():
    if not students:
        return
    order = simpledialog.askstring("5. Sort Records", "Type 'asc' or 'desc':", initialvalue="desc")
    if not order:
        return
    reverse = order.strip().lower() != "asc"
    sorted_list = sorted(students, key=total_mark, reverse=reverse)
    label = "DESCENDING" if reverse else "ASCENDING"
    lines = [f"SORTED STUDENT RECORDS ({label})", "=" * 48, ""]
    for s in sorted_list:
        lines.append(format_record(s))
        lines.append("-" * 48)
    show_output("\n".join(lines))


# Add a new student and save their marks
def add_student():
    code = simpledialog.askstring("6. Add Student", "Student code (1000-9999):")
    if not code or not code.isdigit() or not (1000 <= int(code) <= 9999):
        messagebox.showerror("Invalid Code", "Student code must be between 1000 and 9999.")
        return
    if find_student(code):
        messagebox.showerror("Duplicate", "A student with that code already exists.")
        return
    name = simpledialog.askstring("6. Add Student", "Full name:")
    if not name:
        return
    c1 = simpledialog.askinteger("6. Add Student", "Coursework 1 (0-20):", minvalue=0, maxvalue=20)
    c2 = simpledialog.askinteger("6. Add Student", "Coursework 2 (0-20):", minvalue=0, maxvalue=20)
    c3 = simpledialog.askinteger("6. Add Student", "Coursework 3 (0-20):", minvalue=0, maxvalue=20)
    exam = simpledialog.askinteger("6. Add Student", "Exam mark (0-100):", minvalue=0, maxvalue=100)
    if None in (c1, c2, c3, exam):
        return
    students.append({"code": code, "name": name.strip(), "c1": c1, "c2": c2, "c3": c3, "exam": exam})
    save_students()
    view_all()


# Delete a student after confirmation
def delete_student():
    query = simpledialog.askstring("7. Delete Student", "Enter student name or code to delete:")
    if not query:
        return
    student = find_student(query)
    if not student:
        messagebox.showinfo("Not Found", f"No student matching '{query}'.")
        return
    if messagebox.askyesno("Confirm Delete", f"Delete {student['name']} ({student['code']})?"):
        students.remove(student)
        save_students()
        view_all()


# Update a student's details or marks
def update_student():
    query = simpledialog.askstring("8. Update Student", "Enter student name or code to update:")
    if not query:
        return
    student = find_student(query)
    if not student:
        messagebox.showinfo("Not Found", f"No student matching '{query}'.")
        return
    field = simpledialog.askstring(
        "Update Field",
        "Choose field to update: name, code, c1, c2, c3, or exam"
    )
    if not field:
        return
    field = field.strip().lower()
    if field == "name":
        val = simpledialog.askstring("Update Name", "New name:", initialvalue=student["name"])
        if val:
            student["name"] = val.strip()
    elif field == "code":
        val = simpledialog.askstring("Update Code", "New code (1000-9999):", initialvalue=student["code"])
        if val and val.isdigit() and 1000 <= int(val) <= 9999:
            student["code"] = val
    elif field in ("c1", "c2", "c3"):
        val = simpledialog.askinteger(f"Update {field.upper()}", "New mark (0-20):", initialvalue=student[field], minvalue=0, maxvalue=20)
        if val is not None:
            student[field] = val
    elif field == "exam":
        val = simpledialog.askinteger("Update Exam", "New exam mark (0-100):", initialvalue=student["exam"], minvalue=0, maxvalue=100)
        if val is not None:
            student["exam"] = val
    else:
        messagebox.showerror("Invalid Field", "Choose name, code, c1, c2, c3, or exam.")
        return
    save_students()
    show_output(f"UPDATED RECORD\n{'=' * 48}\n\n{format_record(student)}")


# Create the main application window
root = tk.Tk()
root.title("Student Manager — Academic Ledger")
root.geometry("1040x680")
root.configure(bg="#F8F9FB")

# Create the sidebar and menu buttons
sidebar = tk.Frame(root, bg="#0F172A", width=260, padx=18, pady=24)
sidebar.pack(side=tk.LEFT, fill=tk.Y)
sidebar.pack_propagate(False)

tk.Label(sidebar, text="Student Manager", font=("Georgia", 18, "bold"), bg="#0F172A", fg="#FFFFFF").pack(anchor="w")
tk.Label(sidebar, text="Academic Marks Ledger", font=("Segoe UI", 10), bg="#0F172A", fg="#94A3B8").pack(anchor="w", pady=(2, 20))

# Connect each menu option to its function
menu_items = [
    ("1. View all student records", view_all),
    ("2. View individual record", view_individual),
    ("3. Highest total score", show_highest),
    ("4. Lowest total score", show_lowest),
    ("5. Sort student records", sort_records),
    ("6. Add student record", add_student),
    ("7. Delete student record", delete_student),
    ("8. Update student record", update_student),
]

for label, handler in menu_items:
    tk.Button(
        sidebar,
        text=label,
        command=handler,
        anchor="w",
        relief="flat",
        bg="#1E293B",
        fg="#F8FAFC",
        activebackground="#1D4ED8",
        activeforeground="#FFFFFF",
        font=("Segoe UI", 10),
        padx=12,
        pady=8,
        cursor="hand2",
    ).pack(fill=tk.X, pady=4)

# Quit button
tk.Button(
    sidebar,
    text="Quit",
    command=root.destroy,
    relief="flat",
    bg="#334155",
    fg="#F8FAFC",
    font=("Segoe UI", 10),
    pady=8,
    cursor="hand2",
).pack(side=tk.BOTTOM, fill=tk.X)

# Create the main area for displaying student information
main_frame = tk.Frame(root, bg="#F8F9FB", padx=24, pady=24)
main_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

output = tk.Text(
    main_frame,
    font=("Consolas", 11),
    bg="#FFFFFF",
    fg="#0F172A",
    relief="solid",
    bd=1,
    padx=20,
    pady=20,
    wrap=tk.WORD,
    state="disabled",
)
output.pack(fill=tk.BOTH, expand=True)

# Load records, display them and start the application
load_students()
view_all()
root.mainloop()

