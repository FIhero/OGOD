import psycopg2
from config import config


def create_database():
    """Создает базу данных hh_vacancies"""
    try:
        db_params = config()

        conn = psycopg2.connect(
            dbname=db_params["database"],
            user=db_params["user"],
            password=db_params["password"],
            host=db_params["host"],
            port=db_params["port"],
        )
        conn.autocommit = True
        cur = conn.cursor()

        cur.execute("DROP DATABASE IF EXISTS hh_vacancies")
        cur.execute("CREATE DATABASE hh_vacancies")

        cur.close()
        conn.close()
        print("База данных hh_vacancies создана")
    except Exception as e:
        print(f"Ошибка создания БД: {e}")


def create_tables():
    """Создает таблицы в базе данных"""
    try:
        db_params = config()

        conn = psycopg2.connect(
            dbname=db_params["database"],
            user=db_params["user"],
            password=db_params["password"],
            host=db_params["host"],
            port=db_params["port"],
        )
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                company_id SERIAL PRIMARY KEY,
                hh_id INTEGER UNIQUE NOT NULL,
                name VARCHAR(255) NOT NULL,
                url VARCHAR(255)
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS vacancies (
                vacancy_id SERIAL PRIMARY KEY,
                hh_id INTEGER UNIQUE NOT NULL,
                company_hh_id INTEGER NOT NULL REFERENCES companies(hh_id),
                title VARCHAR(255) NOT NULL,
                salary_from INTEGER,
                salary_to INTEGER,
                currency VARCHAR(10),
                url VARCHAR(255)
            )
        """)

        conn.commit()
        cur.close()
        conn.close()
        print("Таблицы созданы/проверены")

    except Exception as e:
        print(f"Ошибка создания таблиц: {e}")


if __name__ == "__main__":
    create_database()
    create_tables()