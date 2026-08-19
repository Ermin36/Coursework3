import os
from psycopg2 import sql

from dotenv import load_dotenv

from src.database import ColumnData, DataBase
from src.vacancies import Employee, Vacancy


class DBCreate:
    database: DataBase
    _acc_data: list[str]

    def __init__(self) -> None:
        self._acc_data = self._get_acc_database()
        host, user, password, db_name = self._acc_data

        db_list = DataBase.db_list(host, user, password)
        if db_name not in db_list:
            connect = DataBase.connect_db(host, user, password)
            connect.autocommit = True
            with connect.cursor() as cursor:
                cursor.execute(
                    sql.SQL("CREATE DATABASE {};").format(sql.Identifier(db_name))
                )
                connect.commit()
                cursor.close()
                connect.close()
        self.database = DataBase(host, user, password, db_name)
        self._create_db()

    @staticmethod
    def _get_acc_database() -> list:
        load_dotenv()

        data = [os.getenv("DB_HOST"), os.getenv("DB_USER"), os.getenv("DB_PASSWORD"), os.getenv("DB_NAME")]
        return data

    def _create_db(self) -> None:

        if "hh_ru" in self.database.schemas:
            self.database.tables.drop("vacancies", "hh_ru")
            self.database.tables.drop("employees", "hh_ru")
            self.database.commit()
        else:
            self.database.schemas.create("hh_ru")
            self.database.commit()

        employees_columns = [
            ColumnData("id", "integer"),
            ColumnData("name", "varchar(50)", False),
            ColumnData("url", "text"),
        ]
        self.database.tables.create("employees", "hh_ru", employees_columns)

        vacancies_columns = [
            ColumnData("id", "integer"),
            ColumnData("name", "varchar(50)", False),
            ColumnData("min_salary", "integer", False),
            ColumnData("max_salary", "integer", False),
            ColumnData("id_employee", "integer references hh_ru.employees(id)", False),
            ColumnData("url", "text"),
        ]
        self.database.tables.create("vacancies", "hh_ru", vacancies_columns)
        self.database.commit()

    def write_db(self, vacancies: list[Vacancy]) -> None:

        employees_dict: dict[str, Employee] = {vacancy.employee.employee_id: vacancy.employee for vacancy in vacancies}

        employees: list[Employee] = list(employees_dict.values())

        for employee in employees:
            self.database.cursor.execute(
                "insert into hh_ru.employees (id, name, url) values (%s, %s, %s);", employee.get_sql()
            )
            self.database.commit()

        for vacancy in vacancies:
            self.database.cursor.execute(
                "insert into hh_ru.vacancies (id, name, min_salary, max_salary, id_employee, url) "
                "values (%s, %s, %s, %s, %s, %s);",
                vacancy.get_sql(),
            )
            self.database.commit()
