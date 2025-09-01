from src.api import HHAPI
from src.db_manager import DBManager

def save_company_and_vacancies(company_id: int):
    """Сохраняет компанию и её вакансии в БД"""
    api = HHAPI()
    db = DBManager()

    company_data = api.get_company_info(company_id)
    vacancies_data = api.get_company_vacancies(company_id)

    if not company_data or 'hh_id' not in company_data:
        print(f"Не удалось получить данные для компании {company_id}")
        return

    db.cur.execute(
        """INSERT INTO companies (hh_id, name, url)
           VALUES (%s, %s, %s)
           ON CONFLICT (hh_id) DO UPDATE SET 
            name = EXCLUDED.name,
            url = EXCLUDED.url""",
        (company_data["hh_id"], company_data["name"], company_data["url"])
    )

    for vacancy in vacancies_data:
        db.cur.execute(
            """INSERT INTO vacancies (hh_id, company_hh_id, title, salary_from, salary_to, currency, url)
               VALUES (%s, %s, %s, %s, %s, %s, %s)
               ON CONFLICT (hh_id) DO UPDATE SET 
                company_hh_id = EXCLUDED.company_hh_id,
                title = EXCLUDED.title,
                salary_from = EXCLUDED.salary_from,
                salary_to = EXCLUDED.salary_to,
                currency = EXCLUDED.currency,
                url = EXCLUDED.url""",
            (vacancy["hh_id"], company_data["hh_id"], vacancy["title"],
             vacancy["salary_from"], vacancy["salary_to"],
             vacancy["currency"], vacancy["url"])
        )

    db.conn.commit()

    print(f"Сохранено: {len(vacancies_data)} вакансий для {company_data['name']}")
