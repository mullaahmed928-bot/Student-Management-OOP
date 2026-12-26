import json
from pathlib import Path


class Student:
    """Represents a student and their marks for each course."""

    def __init__(self, student_id, name):
        student_id = str(student_id).strip()
        name = str(name).strip()

        if not student_id:
            raise ValueError("Student ID cannot be empty.")
        if not name:
            raise ValueError("Student name cannot be empty.")

        self.student_id = student_id
        self.name = name
        self.marks = {}  # {course_id: [mark1, mark2, ...]}

    def add_mark(self, course_id, mark):
        """Add a mark for a course. Marks must be between 0 and 100."""
        course_id = str(course_id).strip()
        if not course_id:
            raise ValueError("Course ID cannot be empty.")

        try:
            mark = float(mark)
        except (TypeError, ValueError):
            raise ValueError("Mark must be a number.") from None

        if not 0 <= mark <= 100:
            raise ValueError("Mark must be between 0 and 100.")

        self.marks.setdefault(course_id, []).append(mark)

    def calculate_average(self, course_id):
        """Return the average mark for a course, or None if no marks exist."""
        course_marks = self.marks.get(str(course_id), [])
        if not course_marks:
            return None
        return sum(course_marks) / len(course_marks)

    def calculate_grade(self, course_id):
        """Convert the course average into a letter grade."""
        average = self.calculate_average(course_id)
        if average is None:
            return None
        if average >= 90:
            return "A"
        if average >= 80:
            return "B"
        if average >= 70:
            return "C"
        if average >= 60:
            return "D"
        return "F"

    def to_dict(self):
        return {
            "student_id": self.student_id,
            "name": self.name,
            "marks": self.marks,
        }

    @classmethod
    def from_dict(cls, data):
        student = cls(data["student_id"], data["name"])
        marks = data.get("marks", {})
        if not isinstance(marks, dict):
            raise ValueError("Student marks must be a dictionary.")

        for course_id, course_marks in marks.items():
            if not isinstance(course_marks, list):
                raise ValueError("Each course's marks must be a list.")
            for mark in course_marks:
                student.add_mark(course_id, mark)
        return student


class Course:
    """Represents a course and the students enrolled in it."""

    def __init__(self, course_id, name):
        course_id = str(course_id).strip()
        name = str(name).strip()

        if not course_id:
            raise ValueError("Course ID cannot be empty.")
        if not name:
            raise ValueError("Course name cannot be empty.")

        self.course_id = course_id
        self.name = name
        self.enrolled_student_ids = []

    def enroll_student(self, student_id):
        student_id = str(student_id).strip()
        if not student_id:
            raise ValueError("Student ID cannot be empty.")
        if student_id not in self.enrolled_student_ids:
            self.enrolled_student_ids.append(student_id)

    def to_dict(self):
        return {
            "course_id": self.course_id,
            "name": self.name,
            "enrolled_student_ids": self.enrolled_student_ids,
        }

    @classmethod
    def from_dict(cls, data):
        course = cls(data["course_id"], data["name"])
        enrolled = data.get("enrolled_student_ids", [])
        if not isinstance(enrolled, list):
            raise ValueError("Enrolled student IDs must be a list.")
        for student_id in enrolled:
            course.enroll_student(student_id)
        return course


class StudentManagementSystem:
    """Coordinates students and courses and stores them in a JSON file."""

    def __init__(self):
        self.students = {}
        self.courses = {}

    def add_student(self, student_id, name):
        student_id = str(student_id).strip()
        if student_id in self.students:
            raise ValueError("A student with this ID already exists.")
        student = Student(student_id, name)
        self.students[student_id] = student
        return student

    def add_course(self, course_id, name):
        course_id = str(course_id).strip()
        if course_id in self.courses:
            raise ValueError("A course with this ID already exists.")
        course = Course(course_id, name)
        self.courses[course_id] = course
        return course

    def enroll_student(self, student_id, course_id):
        student_id = str(student_id).strip()
        course_id = str(course_id).strip()
        if student_id not in self.students:
            raise ValueError("Student not found.")
        if course_id not in self.courses:
            raise ValueError("Course not found.")
        self.courses[course_id].enroll_student(student_id)

    def add_mark(self, student_id, course_id, mark):
        student_id = str(student_id).strip()
        course_id = str(course_id).strip()
        if student_id not in self.students:
            raise ValueError("Student not found.")
        if course_id not in self.courses:
            raise ValueError("Course not found.")
        if student_id not in self.courses[course_id].enrolled_student_ids:
            raise ValueError("Student must be enrolled in the course first.")
        self.students[student_id].add_mark(course_id, mark)

    def save(self, filename="students.json"):
        """Save all students and courses to a UTF-8 JSON file."""
        data = {
            "students": [
                student.to_dict()
                for student in self.students.values()
            ],
            "courses": [
                course.to_dict()
                for course in self.courses.values()
            ],
        }
        path = Path(filename)
        with path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

    @classmethod
    def load(cls, filename="students.json"):
        """Load a system from JSON. A missing file produces an empty system."""
        path = Path(filename)
        system = cls()

        if not path.exists():
            return system

        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError("The JSON file is not valid.") from error

        if not isinstance(data, dict):
            raise ValueError("JSON data must be an object.")

        for student_data in data.get("students", []):
            student = Student.from_dict(student_data)
            if student.student_id in system.students:
                raise ValueError("Duplicate student ID in JSON file.")
            system.students[student.student_id] = student

        for course_data in data.get("courses", []):
            course = Course.from_dict(course_data)
            if course.course_id in system.courses:
                raise ValueError("Duplicate course ID in JSON file.")
            system.courses[course.course_id] = course

        # Check that course enrolments refer to students in this file.
        for course in system.courses.values():
            for student_id in course.enrolled_student_ids:
                if student_id not in system.students:
                    raise ValueError(
                        "Course {} refers to unknown student {}.".format(
                            course.course_id, student_id
                        )
                    )

        # Check that marks refer to courses in this file.
        for student in system.students.values():
            for course_id in student.marks:
                if course_id not in system.courses:
                    raise ValueError(
                        "Student {} has marks for unknown course {}.".format(
                            student.student_id, course_id
                        )
                    )
                if student.student_id not in system.courses[course_id].enrolled_student_ids:
                    raise ValueError(
                        "Student {} has marks but is not enrolled in course {}.".format(
                            student.student_id, course_id
                        )
                    )

        return system


if __name__ == "__main__":
    # A small demonstration. The classes can also be imported into other programs.
    system = StudentManagementSystem()
    system.add_student("S001", "Aarav Shah")
    system.add_course("C101", "Python Programming")
    system.enroll_student("S001", "C101")
    system.add_mark("S001", "C101", 85)
    system.add_mark("S001", "C101", 91)

    student = system.students["S001"]
    print("Student:", student.name)
    print("Course:", system.courses["C101"].name)
    print("Average: {:.2f}".format(student.calculate_average("C101")))
    print("Grade:", student.calculate_grade("C101"))

    system.save()
    print("Data saved to students.json")
