import psycopg2
from psycopg2._psycopg import cursor
from typing import Any, Iterator


#host = 'localhost', user = 'rikki', password = '5535256665', dbname = 'demo'
class _SchemaProxy:

    database: DataBase
    _schemas: list[str]

    def __init__(self, database: DataBase) -> None:
        self.database = database
        self._schemas = self._get_schemas()

    def _get_schemas(self) -> list[str]:
        self.database.cursor.execute("select schema_name from information_schema.schemata")
        data = self.database.cursor.fetchall()
        return [item[0] for item in data if item[0] not in ('information_schema', 'pg_catalog', 'pg_toast')]

    def create(self, name: str) -> bool:
        """
        Создаёт схему
        :param name: имя схемы
        :return: успешность выполнения
        """
        if name not in self._schemas:
            self.database.cursor.execute("create schema {};".format(name))
            self.database.commit()
            self._schemas.append(name)
            return True
        return False

    def drop(self, name: str) -> bool:
        """
        Удаляет схему
        :param name: имя схемы
        :return: успешносить выполнения
        """
        if name in self._schemas:
            self.database.cursor.execute("drop schema {};".format(name))
            self.database.commit()
            self._schemas.remove(name)
            return True
        return False

    def __contains__(self, item: str) -> bool:
        return item in self._schemas

    def __iter__(self) -> Iterator[str]:
        return iter(self._schemas)


class _TableProxy:

    database: DataBase
    _tables: list[str]

    def __init__(self, database: DataBase) -> None:
        self.database = database
        self._tables = self._get_tables()

    def _get_tables(self) -> list[str]:

        schemas = list(self.database.schemas)
        tables = []
        for schema in schemas:
            self.database.cursor.execute("select table_name "
                "from information_schema.tables where table_schema = '{}' and table_type = 'BASE TABLE'".format(schema))
            data = self.database.cursor.fetchall()
            data = [item[0] for item in data]
            tables += data

        return tables

    def create(self, name: str, schema_name: str = None) -> bool:
        """
        Создаёт таблицу
        :param name: имя таблицы
        :param schema_name: имя схемы (по умолчанию None)
        :return: успешность выполнения
        """
        data_name = name
        if name not in self._tables:
            if schema_name is not None:
                if schema_name in self.database.schemas:
                    data_name = f'{schema_name}.{name}'
                else:
                    return False
            self.database.cursor.execute("create table {}();".format(data_name))
            self.database.commit()
            self._tables.append(name)
            return True
        return False

    def drop(self, name: str) -> bool:
        """
        Удаляет таблицу
        :param name: имя таблицы
        :return: успешность выполнения
        """
        if name in self._tables:
            self.database.cursor.execute("drop table {};".format(name))
            self.database.commit()
            self._tables.remove(name)
            return True
        return False

    def __contains__(self, item: str) -> bool:
        return item in self._tables

    def __iter__(self) -> Iterator[str]:
        return iter(self._tables)


class DataBase:

    _cursor: cursor
    _name: str
    _connection: Any
    _schemas: _SchemaProxy
    _tables: _TableProxy

    def __init__(self, host: str, user: str, password: str, dbname: str, port: int = 5432) -> None:

        self.name = dbname
        self._connection = self._connect(host=host, user=user, password=password, dbname=dbname, port=port)
        self._cursor = self._connection.cursor()
        self._schemas = _SchemaProxy(self)
        self._tables = _TableProxy(self)

    @staticmethod
    def _connect(host: str, user: str, password: str, dbname: str, port: int) -> Any:

        return psycopg2.connect(host=host, user=user,
                                  password=password, dbname=dbname, port=port, client_encoding="utf-8")

    @property
    def cursor(self) -> cursor:
        return self._cursor

    def commit(self) -> None:
        self._connection.commit()

    @property
    def schemas(self) -> _SchemaProxy:
        return self._schemas

    @property
    def tables(self) -> _TableProxy:
        return self._tables