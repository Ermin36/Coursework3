import os

import dotenv

from src.database.database import DataBase


class DBManager:
    """Класс менеджер"""

    _database: DataBase

    def __init__(self) -> None:
        self._acc_data = self._get_acc_data()
        self._database = DataBase(*self._acc_data)

    @staticmethod
    def _get_acc_data() -> list:
        dotenv.load_dotenv()

        data = [
            os.getenv("DB_HOST"),
            os.getenv("DB_USER"),
            os.getenv("DB_PASSWORD"),
            os.getenv("DB_NAME"),
        ]
        return data

    def get_companies_and_vacancies_count(self) -> dict:
        """
        Функция получения компаний и их количества вакансий
        :return: словарь с именем компании и количеством вакансий
        """
        sql_data = """
            select e.name as company_name, count(v.id)
            from hh_ru.employees e
            left join hh_ru.vacancies v on e.id = v.id_employee
            group by e.name
        """
        self._database.cursor.execute(sql_data)
        company_data = self._database.cursor.fetchall()
        return {company[0]: int(company[1]) for company in company_data}

    def get_all_vacancies(self) -> list[dict]:
        """
        Получение всех вакансий
        :return: список вакансий
        """
        sql_data = """
            select e.name as company_name, v.name, v.min_salary, v.max_salary, v.url
            from hh_ru.vacancies v
            join hh_ru.employees e on v.id_employee = e.id
        """
        self._database.cursor.execute(sql_data)
        vacancies_data = self._database.cursor.fetchall()
        return [
            {"company": data[0], "vacancy": data[1], "salary": (data[2], data[3]), "url": data[4]}
            for data in vacancies_data
        ]

    def get_avg_salary(self) -> float:
        """
        Получение средней суммы по зарлате вакансий
        :return: средняя сумма
        """
        sql_data = """
            select round(avg((v.min_salary + v.max_salary)/2), 2)
            from hh_ru.vacancies v
        """
        self._database.cursor.execute(sql_data)
        avg_salary_data = self._database.cursor.fetchall()
        return float(avg_salary_data[0][0] or 0.0)

    def get_vacancies_with_higher_salary(self) -> list[dict]:
        """
        Функция получения вакансий у которых средняя зарплата выше средней общей по всем
        :return: список вакансий
        """
        avg_salary = self.get_avg_salary()

        sql_data = """
            select e.name, v.name, v.min_salary, v.max_salary, (v.min_salary+v.max_salary)/2 as avg_salary, v.url
            from hh_ru.vacancies v join hh_ru.employees e on v.id_employee = e.id
            where (v.min_salary+v.max_salary)/2 > %s
        """
        self._database.cursor.execute(sql_data, (avg_salary,))
        vacancies_data = self._database.cursor.fetchall()
        return [
            {
                "company_name": data[0],
                "vacancy_name": data[1],
                "salary": (data[2], data[3]),
                "avg_salary": data[4],
                "url": data[5],
            }
            for data in vacancies_data
        ]

    def get_vacancies_with_keyword(self, str_find: str) -> list[dict]:
        """
        Получения вакансий по ключевому слову
        :param str_find: слово для поиска
        :return: список вакансий
        """
        sql_data = """
            select v.id, e.name, v.name, v.url
            from hh_ru.vacancies v join hh_ru.employees e on v.id_employee = e.id
            where v.name like %s
        """
        self._database.cursor.execute(sql_data, (f"%{str_find}%",))
        vacancies_data = self._database.cursor.fetchall()
        return [
            {
                "vacancy_id": data[0],
                "company_name": data[1],
                "vacancy_name": data[2],
                "url": data[3],
            }
            for data in vacancies_data
        ]
