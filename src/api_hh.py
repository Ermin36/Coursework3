import json
from typing import Any

from src.vacancies import Vacancy


class API:

    def __init__(self) -> None:
        self.path = "data/hh_vacancies.json"

    def _get_data(self) -> dict[Any, Any]:

        with open(self.path, "r", encoding="utf-8") as file:
            data: dict = json.load(file) or {}
            return data

    def get_vacancies(self) -> list[Vacancy]:

        data_dict = self._get_data()

        vacancies_list: list[dict] = data_dict.get("items", [])

        vacancies: list[Vacancy] = [Vacancy(data) for data in vacancies_list]

        return vacancies
