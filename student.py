import json
import os

FILE = "students.json"
students = []

# ===================== FILE HANDLING =====================

def load_students():
    """Load student records from JSON file."""
    global students
    if os.path.exists(FILE):
        try:
            with open(FILE, "r") as f:
                students = json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print("Error loading students:", e)
            students = []
    else:
        students = []

def save_students():
    """Save student records to JSON file."""
    try:
        with open(FILE, "w") as f:
            json.dump(students, f, indent=4)
    except IOError as e:
        print("Error saving students:", e)

def main():
    load_students()   

    while True:
        print("\n====== STUDENT MANAGEMENT SYSTEM ======\n")
        print("1   Add Student")
        print("2   View Students")
        print("3   Search for a Student by ID")
        print("4   Update an existing Student record")
        print("5   Delete a Student record")
        print("6   Exit")
        
        choice = input("Enter any number from the menu: ").strip()

        if choice == '1':
            add_student()
        elif choice == '2':
            view_students()
        elif choice == '3':
            search_student()
        elif choice == '4':
            update_student()
        elif choice == '5':
            delete_student()
        elif choice == '6':
            save_students()
            print("=============== GOOD BYE ===============")
            break
        else:
            print("Invalid choice. Please try again.")

def add_student():
    while True:
        try:
            student_id = input("Enter Student ID: ").strip()
            if not student_id.isdigit():
                raise ValueError("ID must be a number.")
            if student_id in [s['id'] for s in students]:
                raise ValueError("Student ID already exists.")
            break
        except ValueError as e:
            print(e)

    while True:
        try:
            name = input("Enter Student Name: ").strip()
            if not name.isalpha():
                raise ValueError("Name should contain only alphabets.")
            break
        except ValueError as e:
            print(e)

    while True:
        try:
            age = input("Enter Student Age: ").strip()
            if not age.isdigit():
                raise ValueError("Age must be a number.")
            break
        except ValueError as e:
            print(e)

    department = input("Enter Student Department: ").strip()

    student = {
        'id': student_id,
        'name': name,
        'age': age,
        'department': department
    }

    students.append(student)
    save_students()
    print(f"Student {name} added successfully.")

def view_students():
    try:
        if not students:
            print("No students found.")
            return
        print("\n----- List of Students -----")
        for student in students:
            print(f"ID: {student['id']}, Name: {student['name']}, Age: {student['age']}, Department: {student['department']}")
    except Exception as e:
        print("Error viewing students:", e)

def search_student():
    try:
        student_id = input("Enter Student ID to search: ").strip()
        if not student_id.isdigit():
            print("ID must be a number.")
            return

        for student in students:
            if student['id'] == student_id:
                print(f"Student found: ID: {student['id']}, Name: {student['name']}, Age: {student['age']}, Department: {student['department']}")
                return
        print("Student not found.")
    except Exception as e:
        print("Error searching student:", e)

def update_student():
    try:
        student_id = input("Enter Student ID to update: ").strip()
        for student in students:
            if student['id'] == student_id:
                new_name = input("Enter new name: ").strip()
                new_age = input("Enter new age: ").strip()
                new_department = input("Enter new department: ").strip()

                if new_age and not new_age.isdigit():
                    print("Invalid age. Must be a number.")
                    return

                if new_name:
                    student['name'] = new_name
                if new_age:
                    student['age'] = new_age
                if new_department:
                    student['department'] = new_department

                save_students()
                print(f"Student {student_id} updated successfully.")
                return
        print("Student not found.")
    except Exception as e:
        print("Error updating student:", e)

def delete_student():
    try:
        student_id = input("Enter Student ID to delete: ").strip()
        if not student_id.isdigit():
            print("ID must be a number.")
            return

        for i, student in enumerate(students):
            if student['id'] == student_id:
                del students[i]
                save_students()
                print(f"Student {student_id} deleted successfully.")
                return
        print("Student not found.")
    except Exception as e:
        print("Error deleting student:", e)

def add(a,b):
    c = a+b
    print(c)

if __name__ == "__main__":
    main()
