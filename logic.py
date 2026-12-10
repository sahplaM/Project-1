from PyQt6.QtWidgets import QMainWindow, QTableWidgetItem
from gui import Ui_MainWindow
from grading import Student, GradeBook
from storage import CsvStorage


class Logic(QMainWindow, Ui_MainWindow):
    """
    Control the Student Gradebook application.
    """

    def __init__(self) -> None:
        """
        Set up the GUI, load saved students, and connect buttons.
        """
        super().__init__()
        self.setupUi(self)

        # Google Gemini helped me generate descriptive comments for certain functions
        # Create grading and storage objects.
        self.__grade_book = GradeBook()
        self.__storage = CsvStorage()

        # Store score labels and input boxes in lists.
        self.__score_labels = [self.label_score_1, self.label_score_2, self.label_score_3, self.label_score_4]
        self.__score_inputs = [self.input_score_1, self.input_score_2, self.input_score_3, self.input_score_4]

        # Connect GUI widgets to their methods.
        self.input_scores.textChanged.connect(self.update_score_boxes)
        self.button_submit.clicked.connect(self.submit)
        self.button_clear.clicked.connect(self.clear_form)

        # Load previously saved students.
        self.__students = self.__storage.load_students()

        # Display saved grades and hide unused score boxes.
        self.display_grades()
        self.update_score_boxes()
        self.input_name.setFocus()

    def update_score_boxes(self) -> None:
        """
        Show only the score fields requested by the score count.
        """
        try:
            score_count = int(self.input_scores.text().strip())
        except ValueError:
            score_count = 0

        if score_count < 1 or score_count > 4:
            score_count = 0

        for index in range(4):
            if index < score_count:
                self.__score_labels[index].show()
                self.__score_inputs[index].show()
            else:
                self.__score_labels[index].hide()
                self.__score_inputs[index].hide()
                self.__score_inputs[index].clear()

    def submit(self) -> None:
        """
        Validate student information, add or update the student,
        calculate grades, and save the gradebook.
        """
        invalid_input = self.input_name

        try:
            # Validate student name.
            name = self.input_name.text().strip()

            if name == '':
                raise ValueError('Please enter a student name')

            # Make sure the student name does not contain numbers.
            for character in name:
                if character.isdigit():
                    raise ValueError('Please enter a valid student name.')

            # Validate number of scores.
            invalid_input = self.input_scores
            score_count_text = self.input_scores.text().strip()

            if score_count_text == '':
                raise ValueError('Please enter the number of scores')

            try:
                score_count = int(score_count_text)
            except ValueError:
                raise ValueError('Number of scores must be a whole number')

            if score_count < 1 or score_count > 4:
                raise ValueError('Number of scores must be between 1 and 4')

            # Validate each individual score.
            scores = []

            for index in range(score_count):
                invalid_input = self.__score_inputs[index]
                score_text = invalid_input.text().strip()

                if score_text == '':
                    raise ValueError(f'Please enter score {index + 1}')

                try:
                    score = int(score_text)
                except ValueError:
                    raise ValueError('Please enter whole number scores')

                if score < 0 or score > 100:
                    raise ValueError('Scores must be integers between 0 and 100')

                scores.append(score)

            # Create a student object.
            student = Student(name, scores)

        except ValueError as error:
            self.label_message.setStyleSheet('color: red;')
            self.label_message.setText(str(error))
            invalid_input.setFocus()
            return

        # Create a copy of the existing student list.
        updated_students = self.__students.copy()
        student_exists = False

        # Check if the student already exists.
        for index in range(len(updated_students)):
            if updated_students[index].get_name().lower() == name.lower():
                updated_students[index] = student
                student_index = index
                student_exists = True
                break

        # Add a new student if the name does not exist.
        if not student_exists:
            updated_students.append(student)
            student_index = len(updated_students) - 1

        # Calculate and save all student grades.
        records = self.__grade_book.calculate_grades(updated_students)
        self.__storage.save_records(records)

        # Update the student list and GUI.
        self.__students = updated_students
        self.display_grades()
        self.clear_form()

        # Display the successful submission message.
        self.label_message.setStyleSheet('color: green;')

        if student_exists:
            self.label_message.setText(f'Updated: {name} | Final: {student.get_final()} | Grade: {records[student_index][6]}')
        else:
            self.label_message.setText(f'Submitted: {name} | Final: {student.get_final()} | Grade: {records[student_index][6]}')

    def display_grades(self) -> None:
        """
        Display all student records and the highest class score.
        """
        records = self.__grade_book.calculate_grades(self.__students)
        self.table_grades.setRowCount(len(records))

        # Display each student record in the table.
        for row_index in range(len(records)):
            record = records[row_index]

            for column_index in range(len(record)):
                item = QTableWidgetItem(str(record[column_index]))
                self.table_grades.setItem(row_index, column_index, item)

        # Display class statistics.
        if len(self.__students) == 0:
            self.label_summary.setText('Students: 0 | Class best: N/A')
        else:
            final_scores = []

            for student in self.__students:
                final_scores.append(student.get_final())

            self.label_summary.setText(f'Students: {len(self.__students)} | Class best: {max(final_scores)}')

    def clear_form(self) -> None:
        """
        Clear only the input fields, leaving saved students unchanged.
        """
        self.input_name.clear()
        self.input_scores.clear()

        for score_input in self.__score_inputs:
            score_input.clear()

        self.update_score_boxes()
        self.label_message.setText('')
        self.input_name.setFocus()