import requests

class HHAPI:
    """Класс для работы с API HeadHunter"""

    def __init__(self):
        self.session = requests.Session()

    def get_company_info(self, company_id: int) -> dict:
        """Получает информацию о компании по ID"""
        url = f"https://api.hh.ru/employers/{company_id}"
        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            return {
                "hh_id": data["id"],
                "name": data["name"],
                "url": data["alternate_url"]
            }
        except requests.exceptions.RequestException as e:
            print(f"Ошибка запроса: {e}")
            return {}


    def get_company_vacancies(self, company_id: int) -> list[dict]:
        """Получает вакансии компании по ID работодателя"""
        url = "https://api.hh.ru/vacancies"
        params = {
            "employer_id": company_id,
            "page": 0,
            "per_page": 10
        }

        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            print(f"Ошибка запроса: {e}")
            return []

        vacancies = []
        for item in data["items"]:
            vacancies.append({
                "hh_id": item["id"],
                "title": item["name"],
                "salary_from": item["salary"]["from"] if item["salary"] else None,
                "salary_to": item["salary"]["to"] if item["salary"] else None,
                "currency": item["salary"]["currency"] if item["salary"] else None,
                "url": item["alternate_url"]
            })

        return vacancies

