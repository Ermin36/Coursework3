from src.database.database import DataBase
from src.db_manager import DBManager
from unittest.mock import Mock, patch
import pytest


class TestDBManager:
    """Тестирование класса DBManager"""

    def test_get_acc_data(self) -> None:
        """Тест получения данных аккаунта от базы данных"""
        with patch('dotenv.load_dotenv') as mock_load_dotenv:
            with patch('os.getenv', side_effect=['test', 'user', 'password', 'name']) as mock_env:
                data = DBManager._get_acc_data()

                mock_load_dotenv.assert_called_once()

                assert mock_env.call_count == 4
                assert type(data) == list
                assert data == ['test', 'user', 'password', 'name']

                mock_env.assert_any_call('DB_HOST')
                mock_env.assert_any_call('DB_USER')
                mock_env.assert_any_call('DB_PASSWORD')
                mock_env.assert_any_call('DB_NAME')

    @pytest.fixture
    def mock_data(self) -> tuple[DBManager, Mock]:
        db = Mock(spec=DataBase)
        db.cursor.execute = Mock()
        db.cursor.fetchall = Mock()

        with patch.object(DBManager, '_get_acc_data'):
            with patch('src.db_manager.DataBase', return_value=db):
                return DBManager(), db

    def test_get_companies_and_vacancies_count(self, mock_data: tuple[DBManager, Mock]) -> None:
        """Тест функции получения компаний и их количества вакансий"""
        manager: DBManager = mock_data[0]
        db: Mock = mock_data[1]
        db.cursor.fetchall.return_value = [['test', 5], ['data', 4]]

        data = manager.get_companies_and_vacancies_count()

        assert type(data) == dict
        assert data == {'test': 5, 'data': 4}

        db.cursor.fetchall.assert_called_once()
        db.cursor.execute.assert_called_once_with("""
            select e.name as company_name, count(v.id)
            from hh_ru.employees e
            left join hh_ru.vacancies v on e.id = v.id_employee
            group by e.name
        """)

    def test_get_all_vacancies(self, mock_data: tuple[DBManager, Mock]) -> None:
        """Тест функции получения всех вакансий"""
        manager: DBManager = mock_data[0]
        db: Mock = mock_data[1]

        db.cursor.fetchall.return_value = [['test', 'vac', 100, 200, 'url']]

        data = manager.get_all_vacancies()

        assert type(data) == list
        assert len(data) == 1
        assert type(data[0]) == dict
        assert data[0] == {
            'company': 'test',
            'vacancy': 'vac',
            'salary': (100, 200),
            'url': 'url'
        }

        db.cursor.fetchall.assert_called_once()
        db.cursor.execute.assert_called_once_with(
        """
            select e.name as company_name, v.name, v.min_salary, v.max_salary, v.url
            from hh_ru.vacancies v
            join hh_ru.employees e on v.id_employee = e.id
        """)

    def test_get_avg_salary(self, mock_data: tuple[DBManager, Mock]) -> None:
        """Тест функции получения средней зарплаты по вакансиям"""
        manager: DBManager = mock_data[0]
        db: Mock = mock_data[1]
        db.cursor.fetchall.return_value = [[20.2]]

        data = manager.get_avg_salary()

        assert type(data) == float
        assert data == 20.2

        db.cursor.fetchall.assert_called_once()
        db.cursor.execute.assert_called_once_with(
        """
            select round(avg((v.min_salary + v.max_salary)/2), 2)
            from hh_ru.vacancies v
        """)

    def test_get_vacancies_with_higher_salary(self, mock_data: tuple[DBManager, Mock]) -> None:
        """Тест получения вакансий выше общего среднего"""
        manager: DBManager = mock_data[0]
        db: Mock = mock_data[1]
        db.cursor.fetchall.return_value = [['test', 'vac', 100, 200, 150, 'url']]

        with patch.object(DBManager, 'get_avg_salary', return_value=142) as mock_get_avg_salary:

            data = manager.get_vacancies_with_higher_salary()

            assert type(data) == list
            assert len(data) == 1
            assert type(data[0]) == dict
            assert data[0] == {
                'company_name': 'test',
                'vacancy_name': 'vac',
                'salary': (100, 200),
                'avg_salary': 150,
                'url': 'url'
            }

            mock_get_avg_salary.assert_called_once()
            db.cursor.fetchall.assert_called_once()
            db.cursor.execute.assert_called_once_with("""
            select e.name, v.name, v.min_salary, v.max_salary, (v.min_salary+v.max_salary)/2 as avg_salary, v.url
            from hh_ru.vacancies v join hh_ru.employees e on v.id_employee = e.id
            where (v.min_salary+v.max_salary)/2 > %s
        """, (142,))

    def test_get_vacancies_with_keyword(self, mock_data: tuple[DBManager, Mock]) -> None:
        """Тест получения вакансии по ключевому слову"""
        manager: DBManager = mock_data[0]
        db: Mock = mock_data[1]
        db.cursor.fetchall.return_value = [['test', 'comp', 'vac', 'url']]

        data = manager.get_vacancies_with_keyword('Python')

        assert type(data) == list
        assert len(data) == 1
        assert type(data[0]) == dict
        assert data[0] == {
            'vacancy_id': 'test',
            'company_name': 'comp',
            'vacancy_name': 'vac',
            'url': 'url'
        }

        db.cursor.fetchall.assert_called_once()
        db.cursor.execute.assert_called_once_with("""
            select v.id, e.name, v.name, v.url
            from hh_ru.vacancies v join hh_ru.employees e on v.id_employee = e.id
            where v.name like %s
        """, ('%Python%', ))