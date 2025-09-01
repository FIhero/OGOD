import psycopg2
import pytest

from config import config
from src.db_manager import DBManager


@pytest.fixture(scope="module")
def db_params():
    """Читает параметры подключения к БД из database.ini"""
    return config(filename="C:/Users/sveta/PycharmProjects/OGOD/database.ini")


@pytest.fixture(scope="module")
def test_db(db_params):
    """Тестовая БД"""
    user = db_params["user"]
    password = db_params["password"]
    host = db_params["host"]
    port = db_params["port"]

    conn = psycopg2.connect(
        dbname="postgres",
        user=user,
        password=password,
        host=host,
        port=port,
    )
    conn.autocommit = True
    cur = conn.cursor()

    test_db_name = "test_hh_vacancies"

    try:
        cur.execute(f"DROP DATABASE {test_db_name}")
    except psycopg2.Error:
        pass
    cur.execute(f"CREATE DATABASE {test_db_name}")
    cur.close()
    conn.close()

    yield test_db_name


@pytest.fixture(scope="module")
def test_db_connection(test_db, db_params):
    """Возвращает соединение с тестовой БД."""
    user = db_params["user"]
    password = db_params["password"]
    host = db_params["host"]
    port = db_params["port"]

    conn = psycopg2.connect(
        dbname=test_db,
        user=user,
        password=password,
        host=host,
        port=port,
    )
    yield conn
    conn.close()


@pytest.fixture(scope="module")
def create_tables(test_db_connection):
    """Создает таблицы в тестовой БД."""
    cur = test_db_connection.cursor()

    cur.execute(
        """
        CREATE TABLE companies (
            company_id SERIAL PRIMARY KEY,
            hh_id INTEGER UNIQUE NOT NULL,
            name VARCHAR(255) NOT NULL,
            url VARCHAR(255)
        );
    """
    )

    cur.execute(
        """
        CREATE TABLE vacancies (
            vacancy_id SERIAL PRIMARY KEY,
            hh_id INTEGER UNIQUE NOT NULL,
            company_hh_id INTEGER NOT NULL REFERENCES companies(hh_id),
            title VARCHAR(255) NOT NULL,
            salary_from INTEGER,
            salary_to INTEGER,
            currency VARCHAR(10),
            url VARCHAR(255)
        );
    """
    )

    test_db_connection.commit()
    cur.close()


@pytest.fixture(scope="module")
def fill_test_data(test_db_connection):
    """Заполняет тестовую БД данными."""
    cur = test_db_connection.cursor()

    test_companies = [
        (1, "Ростик", "https://rostik.ru"),
        (2, "Данте", "https://dante-clinic.ru"),
        (3, "Вятка", "https://vyatka-market.ru"),
        (4, "Витя", "https://vitya-ne-zakladyvat.ru"),
        (5, "ООО Мольберт", "https://tank-art.ru"),
    ]
    for company in test_companies:
        cur.execute(
            "INSERT INTO companies (hh_id, name, url) VALUES (%s, %s, %s)", company
        )

    test_vacancies = [
        (
            1,
            1,
            "Программист-Java",
            120000,
            150000,
            "RUR",
            "https://rostik.ru/vacancy/1",
        ),
        (
            2,
            1,
            "Фронтенд-разработчик",
            120000,
            None,
            "RUR",
            "https://rostik.ru/vacancy/2",
        ),
        (3, 2, "Проктолог", 23000, None, "RUR", "https://dante-clinic.ru/vacancy/3"),
        (4, 2, "Нефролог", 25000, 30000, "RUR", "https://dante-clinic.ru/vacancy/4"),
        (
            5,
            3,
            "Продавец-консультант",
            53000,
            None,
            "RUR",
            "https://vyatka-market.ru/vacancy/5",
        ),
        (
            6,
            4,
            "Закладчик",
            250000,
            None,
            "RUR",
            "https://vitya-ne-zakladyvat.ru/vacancy/6",
        ),
        (7, 1, "Таксист", 120000, None, "RUR", "https://rostik.ru/vacancy/7"),
        (
            8,
            2,
            "Терапевт-Эндокринолог",
            50000,
            None,
            "RUR",
            "https://dante-clinic.ru/vacancy/8",
        ),
        (9, 5, "Маркетолог", 43000, None, "RUR", "https://tank-art.ru/vacancy/9"),
        (10, 5, "Бармен", 56000, None, "RUR", "https://tank-art.ru/vacancy/10"),
    ]
    for vacancy in test_vacancies:
        cur.execute(
            """
            INSERT INTO vacancies (hh_id, company_hh_id, title, salary_from, salary_to, currency, url)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
            vacancy,
        )

    test_db_connection.commit()
    cur.close()


@pytest.fixture(scope="module")
def db_manager(test_db, db_params, create_tables, fill_test_data):
    """Создает DBManager для тестовой БД."""
    test_params = db_params.copy()
    test_params["database"] = test_db

    manager = DBManager(db_params=test_params)
    yield manager
    manager.__del__()


def test_get_companies_and_vacancies_count(db_manager):
    """Проверка списка компаний и численность вакансий в них"""
    result = db_manager.get_companies_and_vacancies_count()
    result_dict = dict(result)

    assert result_dict["Ростик"] == 3
    assert result_dict["Данте"] == 3
    assert result_dict["Вятка"] == 1
    assert result_dict["Витя"] == 1
    assert result_dict["ООО Мольберт"] == 2
    assert len(result) == 5


def test_get_avg_salary(db_manager):
    """Проверка вычисления средней зп"""
    result = db_manager.get_avg_salary()
    expected_avg_salary = 86000.0

    assert result == expected_avg_salary
    assert isinstance(result, float)


def test_get_vacancies_with_higher_salary(db_manager):
    """Проверка вакансий с зп выше средней"""
    result = db_manager.get_vacancies_with_higher_salary()
    expected_vacancies_titles = [
        "Программист-Java",
        "Фронтенд-разработчик",
        "Закладчик",
        "Таксист",
    ]

    result_titles = [vacancy[3] for vacancy in result]
    for expected_title in expected_vacancies_titles:
        assert expected_title in result_titles

    assert "Проктолог" not in result_titles


def test_get_vacancies_with_keyword(db_manager):
    """Проверка функции поиска вакансий по ключу"""
    keyword1 = "Про"

    result = db_manager.get_vacancies_with_keyword(keyword1)

    assert isinstance(result, list)
    assert len(result) == 3

    result_titles = [vacancy[3] for vacancy in result]
    assert "Программист-Java" in result_titles
    assert "Проктолог" in result_titles
    assert "Продавец-консультант" in result_titles
