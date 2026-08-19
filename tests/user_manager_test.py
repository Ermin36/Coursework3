from typing import Any, Callable
from unittest.mock import patch, Mock, DEFAULT
from src.db_manager import DBManager
from src.user_manager import UserManager
import pytest


class TestUserManager:

    @pytest.fixture
    def user_manager(self) -> UserManager:
        """Тест инициализации"""
        self.db = Mock(spec=DBManager)

        user = UserManager(self.db)

        assert user.quest == {
            "msg": "Выберете запрос:",
            "data": [
                "Получить компании и количество вакансий",
                "Получение всех вакансий",
                "Получение средней зараплаты по вакансиям",
                "Получение вакансий с зарпалтой выше среднего",
                "Получение вакансий по ключевому слову"
            ],
        }
        assert user.manager == self.db
        assert user.functions == {
            "1": user._get_companies_and_vacancies_count,
            "2": user._get_all_vacancies,
            "3": user._get_avg_salary,
            "4": user._get_vacancies_with_higher_salary,
            "5": user._get_vacancies_with_keyword
        }
        return user

    def test_get_companies_and_vacancies_count(self, user_manager: UserManager) -> None:

        with patch.object(self.db, "get_companies_and_vacancies_count", return_value={'Test': 1}):
            with patch.multiple('builtins', print=DEFAULT, input=DEFAULT) as mocks:

                mock_print: Mock = mocks['print']
                mock_input: Mock = mocks['input']

                user_manager._get_companies_and_vacancies_count()

                mock_print.assert_called_once_with("\nСписок:\nTest: 1\n")
                assert mock_input.call_count == 1

    def test_get_all_vacancies(self, user_manager: UserManager) -> None:

        value = [{
            "company": 'Test',
            "vacancy": 'Name',
            'salary': (100, 200),
            'url': 'Url'
        }]

        with patch.object(self.db, "get_all_vacancies", return_value=value):
            with patch.multiple('builtins', print=DEFAULT, input=DEFAULT) as mocks:

                mock_print: Mock = mocks['print']
                mock_input: Mock = mocks['input']

                mock_input.return_value = 'q'

                user_manager._get_all_vacancies()

                assert mock_input.call_count == 1
                assert mock_print.call_count == 5

                expected = (
                    '\nИмя компании: Test',
                    'Имя вакансии: Name',
                    'Зарплата: 100/200',
                    'Ссылка: Url\n',
                    'Список: 1/1'
                )
                for expect in expected:
                    mock_print.assert_any_call(expect)

    def test_get_avg_salary(self, user_manager: UserManager) -> None:

        value = 345.2

        with patch.object(self.db, "get_avg_salary", return_value=value):
            with patch.multiple('builtins', print=DEFAULT, input=DEFAULT) as mocks:

                mock_print: Mock = mocks['print']
                mock_input: Mock = mocks['input']

                user_manager._get_avg_salary()

                assert mock_input.call_count == 1
                assert mock_print.call_count == 1

                mock_print.assert_called_once_with('\nСредняя зарплата по вакансиям: 345.2')

    def test_get_vacancies_with_higher_salary(self, user_manager: UserManager) -> None:

        value = [{
            'company_name': 'Test',
            'vacancy_name': 'Name',
            'salary': (100, 200),
            'avg_salary': 150,
            'url': 'Url'
        }]

        with patch.object(self.db, "get_vacancies_with_higher_salary", return_value=value):
            with patch.multiple('builtins', print=DEFAULT, input=DEFAULT) as mocks:

                mock_print: Mock = mocks['print']
                mock_input: Mock = mocks['input']
                mock_input.return_value = 'q'

                user_manager._get_vacancies_with_higher_salary()

                mock_input.assert_called_once_with("Нажмите 'Enter' для продолжения или 'q' для выхода: ")

                expected = (
                    "\nИмя компании: Test",
                    "Имя вакансии: Name",
                    "Зарплата: 100/200",
                    "Средняя зарплата: 150",
                    "Ссылка: Url\n",
                    "Список: 1/1"
                )

                for expect in expected:
                    mock_print.assert_any_call(expect)

    def test_get_vacancies_with_keyword(self, user_manager: UserManager) -> None:

        value = [{
            'vacancy_id': 3442,
            'company_name': 'Test',
            'vacancy_name': 'Name',
            'url': 'Url'
        }]

        with patch.object(self.db, "get_vacancies_with_keyword", return_value=value):
            with patch.multiple('builtins', print=DEFAULT, input=DEFAULT) as mocks:

                mock_print: Mock = mocks['print']
                mock_input: Mock = mocks['input']
                mock_input.side_effect = ['Python', 'q']

                user_manager._get_vacancies_with_keyword()

                assert mock_input.call_count == 2
                mock_input.assert_any_call('Введите шаблон для поиска: ')
                mock_input.assert_any_call("Нажмите Enter для продолжения или 'q' для выхода\n")

                expected = (
                    "ID Вакансии: 3442",
                    "Имя компании: Test",
                    "Название вакансии: Name",
                    "Ссылка на вакансию: Url\n",
                    "Список: 1/1"
                )

                for expect in expected:
                    mock_print.assert_any_call(expect)

    def test_start(self, user_manager: UserManager) -> None:

        user_manager.quest = {
            "msg": "Test msg",
            "data": ['Q1', 'Q2']
        }
        user_manager.functions = {'1': Mock(), '2': Mock()}

        with patch.multiple('builtins', print=DEFAULT, input=DEFAULT) as mocks:

            mock_print: Mock = mocks['print']
            mock_input: Mock = mocks['input']
            mock_input.side_effect = ['1', '0']

            user_manager.start()

            assert user_manager.functions['1'].call_count == 1
            assert user_manager.functions['2'].call_count == 0

            assert mock_input.call_count == 2
            assert mock_print.call_count == 2

            mock_input.assert_any_call('Ваш ответ: ')
            mock_print.assert_any_call('Test msg\n' '1.Q1\n' '2.Q2\n' '0.Выход\n')