import json
import tempfile
import unittest
from pathlib import Path

from student_management import (
    Course,
    Student,
    StudentManagementSystem,
)


class StudentTests(unittest.TestCase):
    def test_student_average(self):
        student = Student("S1", "Mina")
        student.add_mark("C1", 80)
        student.add_mark("C1", 90)
        self.assertEqual(student.calculate_average("C1"), 85)

    def test_grade_boundaries(self):
        student = Student("S1", "Mina")
        cases = [(95, "A"), (85, "B"), (75, "C"), (65, "D"), (59, "F")]
        for mark, expected_grade in cases:
            with self.subTest(mark=mark):
                student.marks["C1"] = [mark]
                self.assertEqual(student.calculate_grade("C1"), expected_grade)

    def test_reject_invalid_mark(self):
        student = Student("S1", "Mina")
        for mark in (-1, 101, "abc"):
            with self.subTest(mark=mark):
                with self.assertRaises(ValueError):
                    student.add_mark("C1", mark)

    def test_course_enrolment_does_not_duplicate(self):
        course = Course("C1", "Python")
        course.enroll_student("S1")
        course.enroll_student("S1")
        self.assertEqual(course.enrolled_student_ids, ["S1"])

    def test_system_requires_enrolment_before_adding_mark(self):
        system = StudentManagementSystem()
        system.add_student("S1", "Mina")
        system.add_course("C1", "Python")
        with self.assertRaises(ValueError):
            system.add_mark("S1", "C1", 90)

    def test_save_and_load_json(self):
        system = StudentManagementSystem()
        system.add_student("S1", "Mina")
        system.add_course("C1", "Python")
        system.enroll_student("S1", "C1")
        system.add_mark("S1", "C1", 88)

        with tempfile.TemporaryDirectory() as folder:
            filename = Path(folder) / "students.json"
            system.save(filename)
            loaded = StudentManagementSystem.load(filename)

        self.assertEqual(loaded.students["S1"].name, "Mina")
        self.assertEqual(loaded.students["S1"].calculate_grade("C1"), "B")
        self.assertEqual(loaded.courses["C1"].enrolled_student_ids, ["S1"])

    def test_load_missing_file_returns_empty_system(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = Path(folder) / "missing.json"
            loaded = StudentManagementSystem.load(filename)
        self.assertEqual(loaded.students, {})
        self.assertEqual(loaded.courses, {})


if __name__ == "__main__":
    unittest.main()
