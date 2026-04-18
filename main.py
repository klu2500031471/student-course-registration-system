import pandas as pd
import matplotlib.pyplot as plt

students_file = "students.csv"
courses_file = "courses.csv"
registrations_file = "registrations.csv"

# Load CSV files
def load_data():
    try:
        students = pd.read_csv(students_file)
    except:
        students = pd.DataFrame(columns=["id","name","completed_courses"])
        students.to_csv(students_file, index=False)

    try:
        courses = pd.read_csv(courses_file)
    except:
        courses = pd.DataFrame(columns=["code","name","prereqs","day","time","max_seats","seats_filled"])
        courses.to_csv(courses_file, index=False)

    try:
        reg = pd.read_csv(registrations_file)
    except:
        reg = pd.DataFrame(columns=["student_id","course_code"])
        reg.to_csv(registrations_file, index=False)

    return students, courses, reg


# View Courses
def view_courses(courses):
    print("\nAvailable Courses:")
    for _, row in courses.iterrows():
        seats_left = row["max_seats"] - row["seats_filled"]
        print(f"{row['code']} | {row['name']} | {row['day']} {row['time']} | Seats Left: {seats_left}")


# Register Course
def register_course(student, courses, reg):
    code = input("Enter course code: ").upper()

    course = courses[courses["code"] == code]
    if course.empty:
        print("Course not found!")
        return reg, courses

    course = course.iloc[0]

    # Prerequisite check
    completed = str(student["completed_courses"]).split(",")
    prereq = str(course["prereqs"]).split(",")

    if prereq != ["None"]:
        for p in prereq:
            if p not in completed:
                print("Prerequisite not satisfied!")
                return reg, courses

    # Seat check
    if course["seats_filled"] >= course["max_seats"]:
        print("Course Full!")
        return reg, courses

    # Time clash
    student_courses = reg[reg["student_id"] == student["id"]]
    for _, r in student_courses.iterrows():
        c = courses[courses["code"] == r["course_code"]].iloc[0]
        if c["day"] == course["day"] and c["time"] == course["time"]:
            print("Time Clash!")
            return reg, courses

    # Register
    reg.loc[len(reg)] = [student["id"], code]
    courses.loc[courses["code"] == code, "seats_filled"] += 1

    print("Registered Successfully!")
    return reg, courses


# Drop Course
def drop_course(student, reg, courses):
    code = input("Enter course code to drop: ").upper()

    index = reg[(reg["student_id"] == student["id"]) &
                (reg["course_code"] == code)].index

    if len(index) == 0:
        print("Course not found!")
        return reg, courses

    reg = reg.drop(index)
    courses.loc[courses["code"] == code, "seats_filled"] -= 1

    print("Course Dropped!")
    return reg, courses


# Analytics
def show_analytics(reg):
    if reg.empty:
        print("No data!")
        return

    reg["course_code"].value_counts().plot(kind='bar')
    plt.title("Course Registration Count")
    plt.xlabel("Course Code")
    plt.ylabel("Students")
    plt.show()


# Main Program
def main():
    students, courses, reg = load_data()

    sid = int(input("Enter Student ID: "))
    student = students[students["id"] == sid]

    if student.empty:
        print("Student not found!")
        return

    student = student.iloc[0]

    while True:
        print("\n1. View Courses")
        print("2. Register Course")
        print("3. Drop Course")
        print("4. Analytics")
        print("5. Exit")

        ch = input("Enter choice: ")

        if ch == "1":
            view_courses(courses)

        elif ch == "2":
            reg, courses = register_course(student, courses, reg)

        elif ch == "3":
            reg, courses = drop_course(student, reg, courses)

        elif ch == "4":
            show_analytics(reg)

        elif ch == "5":
            break

        else:
            print("Invalid choice!")

        # Save updates
        reg.to_csv(registrations_file, index=False)
        courses.to_csv(courses_file, index=False)


if __name__ == "__main__":
    main()
