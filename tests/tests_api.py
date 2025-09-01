from src.api import HHAPI
import pytest


@pytest.fixture
def mock_company_response():
    """Фикстура, имитирующая ответ API для компании"""
    return {
        "id": 1,
        "name": "Гробовщик",
        "alternate_url": "https://hh.ru/employer/1"
    }


@pytest.fixture
def mock_vacancies_response():
    """Фикстура, имитирующая ответ API для вакансий"""
    return {
        "items": [
            {
                "id": 1,
                "name": "Менеджер по документообороту",
                "salary": {"from": 120000, "to": None, "currency": "RUR"},
                "alternate_url": "https://hh.ru/vacancy/1"
            }
        ],
        "found": 1,
        "pages": 1,
        "page": 0,
        "per_page": 10
    }


def test_get_company_info(requests_mock, mock_company_response):
    """Тестирует получение компании от HH API"""
    api = HHAPI()
    company_id = 1

    requests_mock.get(
        f"https://api.hh.ru/employers/{company_id}",
        json=mock_company_response
    )

    company = api.get_company_info(company_id)

    assert isinstance(company, dict)
    assert company["hh_id"] == 1
    assert company["name"] == "Гробовщик"
    assert company["url"] == "https://hh.ru/employer/1"


def test_get_company_vacancies(requests_mock, mock_vacancies_response):
    """Тестирует получение вакансий от HH API"""
    api = HHAPI()
    company_id = 1

    requests_mock.get(
        "https://api.hh.ru/vacancies",
        json=mock_vacancies_response,
        status_code=200
    )

    vacancies = api.get_company_vacancies(company_id)

    assert isinstance(vacancies, list)
    assert len(vacancies) == 1
    assert vacancies[0]["hh_id"] == 1
    assert vacancies[0]["title"] == "Менеджер по документообороту"
    assert vacancies[0]["salary_from"] == 120000
    assert vacancies[0]["salary_to"] is None
    assert vacancies[0]["currency"] == "RUR"


def test_get_all_vacancies(requests_mock, mock_vacancies_response):
    """Тестирует получение всех вакансий для нескольких компаний"""
    api = HHAPI()
    company_ids = [1, 2]

    for company_id in company_ids:
        requests_mock.get(
            "https://api.hh.ru/vacancies",
            json=mock_vacancies_response,
            status_code=200
        )

    all_vacancies = api.get_all_vacancies(company_ids)

    assert isinstance(all_vacancies, list)
    assert len(all_vacancies) == 2
    assert all_vacancies[0]["hh_id"] == 1
    assert all_vacancies[1]["hh_id"] == 1
