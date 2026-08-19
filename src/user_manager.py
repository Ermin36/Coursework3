from src.db_manager import DBManager


class UserManager:

    quest: dict
    manager: DBManager

    def __init__(self, manager: DBManager) -> None:
        """
        Работа с пользователем
        :param manager: Класс менеджера работы с базой данных
        """
        self.manager = manager
        self.quest = {
            "msg": "Выберете запрос:",
            "data": [
                "Получить компании и количество вакансий",
                "Получение всех вакансий",
                "Получение средней зараплаты по вакансиям",
                "Получение вакансий с зарпалтой выше среднего",
                "Получение вакансий по ключевому слову",
            ],
        }
        self.functions = {
            "1": self._get_companies_and_vacancies_count,
            "2": self._get_all_vacancies,
            "3": self._get_avg_salary,
            "4": self._get_vacancies_with_higher_salary,
            "5": self._get_vacancies_with_keyword,
        }

    def _get_companies_and_vacancies_count(self) -> None:

        data: dict[str, int] = self.manager.get_companies_and_vacancies_count()
        msg = "\nСписок:\n"

        for key, value in data.items():
            msg += f"{key}: {value}\n"

        print(msg)
        input("\n")

    def _get_all_vacancies(self) -> None:

        data_list: list[dict] = self.manager.get_all_vacancies()
        count = len(data_list)
        n = 1

        for vacancy in data_list:

            print(f"\nИмя компании: {vacancy['company']}")
            print(f"Имя вакансии: {vacancy['vacancy']}")
            print(f"Зарплата: {vacancy['salary'][0]}/{vacancy['salary'][1]}")
            print(f"Ссылка: {vacancy['url']}\n")

            print(f"Список: {n}/{count}")
            n += 1

            user_data = input("Нажмите 'Enter' для продолжения или 'q' для выхода: ")

            if user_data.lower() == "q":
                return

    def _get_avg_salary(self) -> None:

        data: float = self.manager.get_avg_salary()

        print(f"\nСредняя зарплата по вакансиям: {data}")
        input("\n")

    def _get_vacancies_with_higher_salary(self) -> None:

        data_list: list[dict] = self.manager.get_vacancies_with_higher_salary()
        count = len(data_list)
        n = 1

        for vacancy in data_list:

            print(f"\nИмя компании: {vacancy['company_name']}")
            print(f"Имя вакансии: {vacancy['vacancy_name']}")
            print(f"Зарплата: {vacancy['salary'][0]}/{vacancy['salary'][1]}")
            print(f"Средняя зарплата: {vacancy['avg_salary']}")
            print(f"Ссылка: {vacancy['url']}\n")

            print(f"Список: {n}/{count}")
            n += 1

            user_data = input("Нажмите 'Enter' для продолжения или 'q' для выхода: ")

            if user_data.lower() == "q":
                return

    def _get_vacancies_with_keyword(self) -> None:

        user_input = input("Введите шаблон для поиска: ")

        if user_input:

            vacancies_list: list[dict] = self.manager.get_vacancies_with_keyword(user_input)

            count = len(vacancies_list)
            n = 1

            for vacancy in vacancies_list:

                print(f"ID Вакансии: {vacancy['vacancy_id']}")
                print(f"Имя компании: {vacancy['company_name']}")
                print(f"Название вакансии: {vacancy['vacancy_name']}")
                print(f"Ссылка на вакансию: {vacancy['url']}\n")
                print(f"Список: {n}/{count}")
                n += 1

                user_input_ = input("Нажмите Enter для продолжения или 'q' для выхода\n")

                if user_input_.lower() == "q":
                    return

    def start(self) -> None:
        n = True
        while n:

            msg = self.quest.get("msg", "") + "\n"
            data = self.quest.get("data", [])

            for i in range(1, len(data) + 1):
                msg = msg + f"{i}.{data[i-1]}\n"
            msg = msg + "0.Выход\n"
            print(msg)

            user_data = input("Ваш ответ: ")

            if user_data.isdigit():
                if user_data == "0":
                    n = False
                elif user_data in self.functions:
                    self.functions[user_data]()
