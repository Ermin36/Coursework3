class Employee:

    employee_id: str
    employee_name: str
    employee_url: str

    def __init__(self, json_data: dict) -> None:
        """
        Класс работодателя
        :param json_data:
            `id`: Идентификатор (int/str),
            `name`: Имя (str),
            `alternate_url`: Ссылка (str)
        """
        self.employee_id = str(json_data.get("id", "0"))
        self.employee_name = json_data.get("name", "")
        self.employee_url = json_data.get("alternate_url", "")

    def get_sql(self) -> tuple[str, str, str]:
        return self.employee_id, self.employee_name, self.employee_url

    def __str__(self) -> str:
        return str(self.employee_id)


class Vacancy:

    vacancy_id: str
    vacancy_name: str
    salary: tuple[int, int]
    employee: Employee
    vacancy_url: str

    def __init__(self, json_data: dict) -> None:
        """
        :param json_data: Словарь с данными вакансии. Ожидается наличие ключей:
            `id`: идентификатор вакансии (int/str),
            `name`: название вакансии (str),
            `salary`: словарь с зарплатой {"from": min, "to": max},
            `employer`: данные работодателя (dict),
            `alternate_url`: ссылка на вакансию (str),

        """
        self.vacancy_id = str(json_data.get("id", "0"))

        self.vacancy_name = json_data.get("name", "")

        salary_data: dict = json_data.get("salary", {})
        salary: tuple[int, int] = (salary_data.get("from", 0), salary_data.get("to", 0))
        self.salary = salary

        employee_data: dict = json_data.get("employer", {})
        self.employee = Employee(employee_data)

        self.vacancy_url = json_data.get("alternate_url", "")

    def get_sql(self) -> tuple[str, str, int, int, str, str]:
        return (
            self.vacancy_id,
            self.vacancy_name,
            self.salary[0],
            self.salary[1],
            str(self.employee),
            self.vacancy_url,
        )
