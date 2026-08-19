from src.database.database import DataBase
import pytest
from unittest.mock import Mock, patch


class TestDataBase:

    @pytest.fixture
    def database(self) -> DataBase:
        """Mock DataBase"""
        connection_mock = Mock()
        cursor_mock = Mock()

        with patch('psycopg2.connect') as connect_mock:
            connect_mock.return_value = connection_mock
            connection_mock.cursor.return_value = cursor_mock
            connect_mock.commit = Mock()

            cursor_mock.fetchall.side_effect = [
                [('public',)],
                [('test',), ('data',)]
            ]

            cursor_mock.execute = Mock()
            db = DataBase(host = 'localhost', user = 'rikki', password = '7743', dbname = 'test')
            return db

    def test_init(self, database: DataBase) -> None:
        """Тест инииализации"""
        assert database._name == 'test'
        assert list(database.schemas) == ['public']
        assert 'public' in database.schemas
        assert list(database.tables) == ['test','data']
        assert 'test' in database.tables

    def test_schemas(self, database: DataBase) -> None:
        """Тест класса _SchemaProxy"""
        database.schemas.create('test')
        assert 'test' in database.schemas
        out = database.schemas.create('test')
        assert out is False

        database.schemas.drop('test')
        assert 'test' not in database.schemas
        out = database.schemas.drop('test')
        assert out is False

    def test_tables(self, database: DataBase) -> None:
        """Тест класса _TableProxy"""
        out = database.tables.create('crea', 'testing')
        assert out is False

        database.tables.create('crea', 'public')
        assert 'crea' in database.tables

        out = database.tables.create('crea')
        assert out is False

        database.tables.drop('crea')
        assert 'crea' not in database.tables
        out = database.tables.drop('crea')
        assert out is False
