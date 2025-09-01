import psycopg2

from config import config


class DBManager:
    def __init__(self, db_params=None):
        if db_params is None:
            db_params = config()

        self.conn = psycopg2.connect(
            dbname=db_params["database"],
            user=db_params["user"],
            password=db_params["password"],
            host=db_params["host"],
            port=db_params["port"],
        )
        self.cur = self.conn.cursor()

    def get_companies_and_vacancies_count(self):
        """Компания + количество вакансий"""
        try:
            self.cur.execute(
                """SELECT c.name, COUNT(v.vacancy_id) 
                                FROM companies c 
                                LEFT JOIN vacancies v ON c.hh_id = v.company_hh_id 
                                GROUP BY c.name"""
            )

            company = self.cur.fetchall()

            if company:
                return company
            else:
                return []
        except Exception as e:
            print(f"Ошибка: {e}")
            return 0.0

    def get_avg_salary(self):
        """Считает среднюю зп"""
        try:
            self.cur.execute(
                "SELECT AVG(salary_from) FROM vacancies WHERE salary_from IS NOT NULL"
            )
            avg_salary = self.cur.fetchone()[0]

            return float(avg_salary) if avg_salary else 0.0

        except Exception as e:
            print(f"Ошибка: {e}")
            return 0.0

    def get_vacancies_with_higher_salary(self):
        """Дает вакансии с зп выше средней"""
        try:
            self.cur.execute(
                """SELECT * FROM vacancies
                                WHERE salary_from > (SELECT AVG((salary_from + salary_to) / 2 ) FROM vacancies)"""
            )
            salary_higher = self.cur.fetchall()
            if salary_higher:
                return salary_higher
            else:
                return []
        except Exception as e:
            print(f"Ошибка: {e}")
            return 0.0

    def get_vacancies_with_keyword(self, keyword):
        """Поиск по ключевому слову"""
        try:
            self.cur.execute(
                "SELECT * FROM vacancies WHERE title LIKE %s", (f"%{keyword}%",)
            )
            result = self.cur.fetchall()
            if result:
                return result
            else:
                print("Вакансии с таким названием не существует")
                return []
        except Exception as e:
            print(f"Ошибка: {e}")
            return 0.0

    def get_all_vacancies(self):
        """Получает все вакансии с указанием компании, названия, зарплаты и ссылки"""
        try:
            self.cur.execute("""
                SELECT c.name, v.title, v.salary_from, v.salary_to, v.currency, v.url
                FROM vacancies v
                JOIN companies c ON v.company_hh_id = c.hh_id
            """)
            return self.cur.fetchall()
        except Exception as e:
            print(f"Ошибка: {e}")
            return []


    def __del__(self):
        """Закрывает соединение с БД (вызывается автоматически)"""
        try:
            self.cur.close()
            self.conn.close()
        except:
            pass




