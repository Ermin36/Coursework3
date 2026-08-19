from src.api_hh import API
from src.db_create import DBCreate
from src.db_manager import DBManager
from src.user_manager import UserManager


def main() -> None:
    #Подклчючаемся к api hh.ru
    api_hh_ru = API()
    #Получаем данные вакансий
    vacancies_data = api_hh_ru.get_vacancies()

    #Создаём таблицы в базе данных
    create_database = DBCreate()

    #Записываем данные
    create_database.write_db(vacancies_data)

    #Создаём менеджера для получения данных о вакансия
    manager = DBManager()

    user_manager = UserManager(manager)
    user_manager.start()

if __name__ == '__main__':
    main()