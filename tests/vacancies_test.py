from src.vacancies import Vacancy, Employee
import pytest

class TestEmployee:

    @pytest.fixture
    def employee(self) -> Employee:
        employee_data = {
            'id': 1,
            'name': 'Test',
            'alternate_url': 'test_data'
        }
        employee: Employee = Employee(employee_data)
        return employee

    def test_init(self, employee: Employee) -> None:
        """Тест инициализации"""

        assert employee.employee_id == "1"
        assert employee.employee_name  == 'Test'
        assert employee.employee_url == 'test_data'

    def test_get_sql(self, employee: Employee) -> None:
        """Тест получения данных для sql"""
        sql_data = employee.get_sql()

        assert type(sql_data) is tuple
        assert len(sql_data) == 3
        assert sql_data == ('1', 'Test', 'test_data')

    def test_string(self, employee: Employee) -> None:
        """Тест получения строки"""

        assert str(employee) == "1"


class TestVacancy:

    @pytest.fixture
    def vacancy(self) -> Vacancy:

        vacancy_data: dict = {
            'id': 12,
            'name': 'Test',
            'salary': {
                'from': 100,
                'to': 200
            },
            'alternate_url': 'vacancy_url'
        }

        vacancy: Vacancy = Vacancy(vacancy_data)
        return vacancy

    def test_init(self, vacancy: Vacancy) -> None:
        """Тест инициализации"""
        assert vacancy.vacancy_id == '12'
        assert vacancy.vacancy_name == 'Test'
        assert vacancy.salary == (100, 200)
        assert type(vacancy.employee) is Employee
        assert vacancy.vacancy_url == 'vacancy_url'

    def test_get_sql(self, vacancy: Vacancy) -> None:
        """Тест получения sql запроса"""
        sql_data = vacancy.get_sql()

        assert type(sql_data) is tuple
        assert len(sql_data) == 6
        assert sql_data == ('12', 'Test', 100, 200, '0', 'vacancy_url')

