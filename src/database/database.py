from typing import Any, Iterator

import psycopg2


# host = 'localhost', user = 'rikki', password = '5535256665', dbname = 'demo'
class ColumnData:

    name: str
    type: str
    is_nullable: bool
    is_primary_key: bool

    def __init__(self, name: str, data_type: str, is_nullable: bool = True, is_primary_key: bool = False) -> None:
        self.name = name
        self.type = data_type
        self.is_nullable = is_nullable
        self.is_primary_key = is_primary_key

    def get_sql(self) -> str:
        return (
            f"{self.name} {self.type} "
            f"{'primary key' if self.is_primary_key else 'not null' if not self.is_nullable else ''}"
        )


class _SchemaProxy:

    database: DataBase
    _schemas: list[str]

    def __init__(self, database: DataBase) -> None:
        self.database = database
        self._schemas = self._get_schemas()

    def _get_schemas(self) -> list[str]:
        self.database.cursor.execute("select schema_name from information_schema.schemata")
        data = self.database.cursor.fetchall()
        return [item[0] for item in data if item[0] not in ("information_schema", "pg_catalog", "pg_toast")]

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

    def drop(self, name: str, is_cascade: bool = False) -> bool:
        """
        Удаляет схему
        :param name: имя схемы
        :param is_cascade: принудительное удаление
        :return: успешносить выполнения
        """
        if name in self._schemas:
            sql_data = "drop schema {} cascade;" if is_cascade else "drop schema {};"
            self.database.cursor.execute(sql_data.format(name))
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
            self.database.cursor.execute(
                "select table_name "
                "from information_schema.tables where table_schema = '{}' and table_type = 'BASE TABLE'".format(schema)
            )
            data = self.database.cursor.fetchall()
            data_ = [item[0] for item in data]
            tables += data_

        return tables

    def create(self, name: str, schema_name: str | None = None, columns: list[ColumnData] | None = None) -> bool:
        """
        Создаёт таблицу
        :param name: имя таблицы
        :param schema_name: имя схемы (по умолчанию None)
        :param columns: столбцы таблицы
        :return: успешность выполнения
        """
        data_name = name

        column_data: str = ""

        if columns:
            columns[0].is_primary_key = True
            column_data = ", ".join([column.get_sql() for column in columns])

        if data_name not in self._tables:
            if schema_name is not None:
                if schema_name in self.database.schemas:
                    data_name = f"{schema_name}.{name}"
                else:
                    return False
            self.database.cursor.execute("create table {}({});".format(data_name, column_data))
            self.database.commit()
            self._tables.append(name)
            return True
        return False

    def drop(self, name: str, schema: str | None = None) -> bool:
        """
        Удаляет таблицу
        :param name: имя таблицы
        :param schema: имя схемы
        :return: успешность выполнения
        """
        if name in self._tables:
            new_name = name
            if schema is not None:
                new_name = "{}.{}".format(schema, name)
            self.database.cursor.execute("drop table {};".format(new_name))
            self.database.commit()
            self._tables.remove(name)
            return True
        return False

    def __contains__(self, item: str) -> bool:
        return item in self._tables

    def __iter__(self) -> Iterator[str]:
        return iter(self._tables)


class DataBase:

    _cursor: psycopg2._psycopg.cursor
    _name: str
    _connection: Any
    _schemas: _SchemaProxy
    _tables: _TableProxy

    def __init__(self, host: str, user: str, password: str, dbname: str, port: int = 5432) -> None:

        self._name = dbname
        self._connection = self._connect(host=host, user=user, password=password, dbname=dbname, port=port)
        self._cursor = self._connection.cursor()
        self._schemas = _SchemaProxy(self)
        self._tables = _TableProxy(self)

    @staticmethod
    def connect_db(host: str, user: str, password: str, port: int = 5432) -> Any:

        return psycopg2.connect(
            host=host, user=user, password=password, dbname='postgres', port=port, client_encoding="utf-8"
        )

    @staticmethod
    def _connect(host: str, user: str, password: str, dbname: str, port: int) -> Any:

        return psycopg2.connect(
            host=host, user=user, password=password, dbname=dbname, port=port, client_encoding="utf-8"
        )

    @classmethod
    def db_list(cls, host: str, user: str, password: str, port: int = 5432) -> list[str]:

        connect = cls.connect_db(host=host, user=user, password=password, port=port)

        with connect.cursor() as cursor:
            cursor.execute("select datname from pg_database")
            data_list = cursor.fetchall()
            cursor.close()
            connect.close()
            return [item[0] for item in data_list]

    @property
    def cursor(self) -> psycopg2._psycopg.cursor:
        return self._cursor

    def commit(self) -> None:
        self._connection.commit()

    @property
    def schemas(self) -> _SchemaProxy:
        return self._schemas

    @property
    def tables(self) -> _TableProxy:
        return self._tables
