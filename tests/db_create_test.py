from src.db_create import DBCreate
from src.database.database import DataBase
from src.vacancies import Vacancy
from unittest.mock import Mock, patch, call
import pytest


class TestDBCreate:

    def test_init(self) -> None:
        """Тестирование инициализации"""
        db = Mock(spec=DataBase)
        with patch.object(DBCreate, '_get_acc_database') as mock_env:
            mock_env.return_value = ['test', 'user', 'password', 'database']
            with patch('src.db_create.DataBase', db) as mock_database:
                mock_database.db_list.return_value = ["database"]
                with patch.object(DBCreate, '_create_db') as mock_create_db:
                    DBCreate()
                    mock_create_db.assert_called_once()
                    mock_database.assert_called_once_with('test', 'user', 'password', 'database')
                    mock_create_db.assert_called_once()

    def test_get_acc_database(self) -> None:
        """Тестирование функции получения данных авторизации в базе данных"""
        with patch("os.getenv", side_effect=['test', 'user', 'password', 'database']) as mock_env:
            data = DBCreate._get_acc_database()
            assert data == ['test', 'user', 'password', 'database']
            assert mock_env.call_count == 4

    @pytest.fixture
    def mock_database(self) -> DataBase:
        """Mock класса DataBase"""
        database = Mock(spec=DataBase)
        database.tables = Mock()
        database.schemas = Mock()
        database.schemas.__contains__ = Mock(return_value=True)
        database.cursor = Mock()
        database.commit = Mock()

        return database

    def test_create_db(self, mock_database: Mock) -> None:
        """Тестирование функции создания схем и таблиц"""
        db_create = Mock(spec=DBCreate)
        db_create.database = mock_database

        DBCreate._create_db(db_create)

        #drop tables
        mock_database.tables.drop.assert_any_call('vacancies', 'hh_ru')
        mock_database.tables.drop.assert_any_call('employees', 'hh_ru')

        #create tables
        assert mock_database.tables.create.call_count == 2
        assert mock_database.commit.call_count == 2

    @pytest.fixture
    def vacancy_list(self) -> list[Vacancy]:
        """"""
        data = [
            Vacancy({
                'id': 1,
                'name': 'Test',
                'salary': {
                    'from': 100,
                    'to': 200,
                },
                'employer': {
                    'id': 12,
                    'name': 'Empl',
                    'alternate_url': 'emp_url'
                },
                'alternate_url': 'vacancy_url'
            })
        ]
        return data

    def test_write_db(self, vacancy_list: list[Vacancy]) -> None:
        """Тест записи данных в DataBase"""

        db_mock = Mock(spec=DataBase)
        db_mock.cursor.execute = Mock()
        db_mock.commit = Mock()

        with patch.object(DBCreate, '_get_acc_database') as mock_env:
            mock_env.return_value = ['1', '2', '3', '4']
            with patch('src.db_create.DataBase', return_value=db_mock):
                with patch.object(DBCreate, '_create_db'):
                    db_create = DBCreate()
                    db_create.write_db(vacancy_list)

        assert db_mock.cursor.execute.call_count == 2
        args = db_mock.cursor.execute.call_args_list
        assert args[0] == call('insert into hh_ru.employees (id, name, url) values (%s, %s, %s);',
                               ('12', 'Empl', 'emp_url'))
        assert args[1] == call('insert into hh_ru.vacancies (id, name, min_salary, max_salary, id_employee, url) '
                               'values (%s, %s, %s, %s, %s, %s);',
                               ('1', 'Test', 100, 200, '12', 'vacancy_url'))
        assert db_mock.commit.call_count == 2

