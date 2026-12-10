import csv
from grading import Student


class CsvStorage:
    """
    Load and save student grades using a CSV file.
    """

    def __init__(self) -> None:
        """
        Set the CSV filename and column headings.
        """
        self.__filename = 'grades.csv'
        self.__headings = ['Name', 'Score 1', 'Score 2', 'Score 3', 'Score 4', 'Final', 'Grade']

    def load_students(self) -> list:
        """
        Load previously saved students or create a new CSV file.
        """
        students = []
        rows = []

        # Try opening and reading the CSV file.
        try:
            input_file = open(self.__filename, 'r')
            reader = csv.reader(input_file)

            for row in reader:
                rows.append(row)

            input_file.close()

        except FileNotFoundError:
            rows = []

        # Add column headings if the file is missing or empty.
        if len(rows) == 0:
            output_file = open(self.__filename, 'a', newline='')
            writer = csv.writer(output_file)
            writer.writerow(self.__headings)
            output_file.close()

        # Skip the column headings and retrieve student information.
        for row in rows[1:]:
            scores = []

            for score in row[1:5]:
                scores.append(int(score))

            student = Student(row[0], scores)
            students.append(student)

        return students

    def save_records(self, records) -> None:
        """
        Save all student records with their updated grades.
        """
        output_file = open(self.__filename, 'w', newline='')
        writer = csv.writer(output_file)

        # Write the column headings.
        writer.writerow(self.__headings)

        # Write each student record.
        for record in records:
            writer.writerow(record)

        output_file.close()