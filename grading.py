class Student:
    """Store a student's name and four attempt scores."""

    def __init__(self, name, scores) -> None:
        """Validate and store a student's scores, padding unused attempts."""
        if name.strip() == '':
            raise ValueError('Please enter a student name')

        if len(scores) < 1 or len(scores) > 4:
            raise ValueError('Number of scores must be between 1 and 4')

        self.__name = name.strip()
        self.__scores = []

        for score in scores:
            if type(score) != int or score < 0 or score > 100:
                raise ValueError('Scores must be integers between 0 and 100')
            self.__scores.append(score)

        # Fill unused attempts with zero.
        while len(self.__scores) < 4:
            self.__scores.append(0)

    def get_name(self) -> str:
        """Return the student's name."""
        return self.__name

    def get_scores(self) -> list:
        """Return a copy of all four scores."""
        return self.__scores.copy()

    def get_final(self) -> int:
        """Return the highest attempt score."""
        return max(self.__scores)


class GradeBook:
    """Calculate curved letter grades for a list of students."""

    def calculate_grades(self, students) -> list:
        """Return CSV records containing scores, final scores and grades."""
        records = []

        if len(students) == 0:
            return records

        final_scores = []
        for student in students:
            final_scores.append(student.get_final())

        best_score = max(final_scores)

        # Use the same grading curve as the original Lab 02.
        for student in students:
            final_score = student.get_final()

            if final_score >= best_score - 10:
                grade = 'A'
            elif final_score >= best_score - 20:
                grade = 'B'
            elif final_score >= best_score - 30:
                grade = 'C'
            elif final_score >= best_score - 40:
                grade = 'D'
            else:
                grade = 'F'

            scores = student.get_scores()
            records.append([student.get_name(), scores[0], scores[1], scores[2], scores[3], final_score, grade])

        return records
