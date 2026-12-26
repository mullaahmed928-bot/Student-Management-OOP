# Student Management System (OOP + JSON)

A beginner-friendly Python project that models students and courses with classes, records marks, calculates averages and letter grades, and saves data in JSON format.

## Features

- `Student` class stores a student's ID, name, and marks by course.
- `Course` class stores course details and enrolled student IDs.
- Add marks only when the student is enrolled in the course.
- Calculate a student's average and grade for each course.
- Validate student/course names, IDs, and marks (0–100).
- Save and load all records using Python's built-in `json` module.
- Seven automated unit tests using `unittest`.

## Grading table

| Average | Grade |
|---:|:---:|
| 90–100 | A |
| 80–89.99 | B |
| 70–79.99 | C |
| 60–69.99 | D |
| Below 60 | F |

A student with no marks for a course has no average or grade yet.

## Project files

```text
Student-Management-OOP/
├── student_management.py
├── students.json
├── test_student_management.py
└── README.md
```

## Requirements

- Python 3.8 or newer
- No third-party packages are required.

## Run the demonstration

```bash
python student_management.py
```

The demonstration creates a sample student and course, adds marks, prints the average and grade, and saves the data to `students.json`.

## Run the automated tests

Run this command from the project folder:

```bash
python -m unittest -v
```

The tests cover average calculation, grade boundaries, invalid marks, duplicate enrolment, enrolment validation, JSON save/load, and loading a missing JSON file.

## Use the classes in your own code

```python
from student_management import StudentManagementSystem

system = StudentManagementSystem()
system.add_student("S002", "Mina Patel")
system.add_course("C102", "Data Analytics")
system.enroll_student("S002", "C102")

system.add_mark("S002", "C102", 82)
system.add_mark("S002", "C102", 90)

student = system.students["S002"]
print(student.calculate_average("C102"))  # 86.0
print(student.calculate_grade("C102"))    # B

system.save("students.json")
```

To load saved data:

```python
system = StudentManagementSystem.load("students.json")
```

## JSON structure

The JSON file contains two top-level lists: `students` and `courses`. Student records store marks grouped by course ID; course records store enrolled student IDs. This keeps the file human-readable and makes the relationship between students and courses explicit.

## Concepts practised

- Object-oriented programming
- Classes, objects, and methods
- Lists and dictionaries
- Input validation and exceptions
- JSON serialization and deserialization
- Automated testing with `unittest`

## Author

Created as a Python development practice project.
