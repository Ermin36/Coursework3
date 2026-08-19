from unittest.mock import patch
from src.api_hh import API
from src.vacancies import Vacancy


class TestAPI:

    def test_init(self) -> None:
        """Тест инициализации"""
        api = API()
        assert type(api) is API
        assert api.path == 'data/hh_vacancies.json'

    def test_get_data(self) -> None:
        """Тест получения данных из файла"""
        api = API()
        with patch('builtins.open') as mock_open:
            with patch('json.load') as mock_load:
                mock_load.return_value = {'test': 'data'}
                data = api._get_data()
                mock_open.assert_called_once()
                mock_load.assert_called_once()
                assert data == {'test': 'data'}

    def test_get_vacancies(self) -> None:
        """Тест получения вакансий"""
        api = API()
        with patch.object(API, '_get_data') as mock_get:
            mock_get.return_value = {"items": [
                {
                  "id": "10000000",
                  "name": "ML инженер",
                  "salary": {
                    "from": 100307,
                    "to": 237024,
                    "currency": "RUR",
                    "gross": False
                  },
                  "employer": {
                    "id": "1002",
                    "name": "Yandex",
                    "alternate_url": "https://hh.ru/employer/1002",
                    "trusted": True
                  },
                  "alternate_url": "https://hh.ru/vacancy/10000000",
                }]}
            data = api.get_vacancies()

            assert type(data) is list
            assert len(data) == 1
            assert type(data[0]) is Vacancy