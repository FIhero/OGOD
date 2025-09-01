import random
import string

import psycopg2
import pytest

from config import config
from src.utils import (
    checking_the_url,
    validate_description,
    validate_id,
    validate_salary, checking_the_company_id, validate_name,
)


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

@pytest.fixture(scope="function")
def setup_vacancy_test_data(test_db_connection):
    """Создает таблицы и данные для тестов вакансий"""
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

    yield

    cur = test_db_connection.cursor()
    cur.execute("DROP TABLE IF EXISTS vacancies CASCADE")
    cur.execute("DROP TABLE IF EXISTS companies CASCADE")
    test_db_connection.commit()
    cur.close()


def test_the_existence_of_a_vacancy_table(test_db_connection, setup_vacancy_test_data):
    """Проверяет существование таблицы вакансий, а также наличие нужных колонок"""
    cursor = test_db_connection.cursor()
    cursor.execute(
        "SELECT column_name, data_type "
        "FROM information_schema.columns "
        "WHERE table_name = 'vacancies' "
        "ORDER BY ordinal_position"
    )
    result = cursor.fetchall()
    expected = [
        ('vacancy_id', 'integer'),
         ('hh_id', 'integer'),
         ('company_hh_id', 'integer'),
         ('title', 'character varying'),
         ('salary_from', 'integer'),
         ('salary_to', 'integer'),
         ('currency', 'character varying'),
         ('url', 'character varying')
    ]
    assert result == expected
    expected_columns = ['vacancy_id', 'hh_id', 'company_hh_id', 'title', 'salary_from', 'salary_to', 'currency', 'url']
    columns = [col[0] for col in result]
    assert columns == expected_columns


def test_add_and_delete_vacancy(test_db_connection, setup_vacancy_test_data):
    """Проверяет добавление и удаление вакансии"""
    cursor = test_db_connection.cursor()

    cursor.execute(
        """
        INSERT INTO vacancies (hh_id, company_hh_id, title, salary_from, salary_to, currency, url)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING vacancy_id
        """,
        (999, 1, "СММ", 10000, 120000, "RUR", "https://yandex.ru"),
    )
    new_id = cursor.fetchone()[0]
    test_db_connection.commit()

    cursor.execute("SELECT title, salary_from, salary_to FROM vacancies WHERE vacancy_id = %s", (new_id,))
    result = cursor.fetchone()
    assert result == ("СММ", 10000, 120000)

    cursor.execute("DELETE FROM vacancies WHERE vacancy_id = %s", (new_id,))
    test_db_connection.commit()

    cursor.execute("SELECT COUNT(*) FROM vacancies WHERE vacancy_id = %s", (new_id,))
    count = cursor.fetchone()[0]
    assert count == 0


def test_error_id():
    """Проверяет неверный тип id"""
    id_error_1 = "ляляля"
    id_error_2 = 120000

    with pytest.raises(TypeError, match="ID должен быть числом"):
        validate_id(id_error_1)
    with pytest.raises(ValueError, match="ID должен быть 4-значным числом"):
        validate_id(id_error_2)


@pytest.mark.parametrize("wrong_id, error, mail", [("neno", TypeError, "ID должен быть числом"),
                                      (909090, ValueError, "ID должен быть 4-значным числом")])
def test_type_error_company_id(wrong_id, error, mail, test_db_connection):
    """Проверка типа и длины ID компании"""
    with pytest.raises(error, match=mail):
        checking_the_company_id(wrong_id, test_db_connection)


@pytest.mark.parametrize("wrong_id, mail", [
    (9999, "Компания с ID 9999 не существует"),
    (0, "ID должен быть 4-значным числом")])
def test_error_non_existing_company_id(wrong_id, mail, test_db_connection, setup_vacancy_test_data):
    """Проверка существования компании по id"""
    with pytest.raises(ValueError, match=mail):
        checking_the_company_id(wrong_id, conn=test_db_connection)


@pytest.mark.parametrize(
    "wrong_url, match_text, error",
    [
        (120, "Ссылка должна быть строкой", TypeError),
        ("", "Ссылка не может быть пустой", ValueError),
        ("lalala", "Ссылка должна начинаться с http:// или https://", ValueError)
    ],
)
def test_wrong_url(wrong_url, match_text, error):
    """Проверяет при неправильном вводе url-ссылок"""
    with pytest.raises(error, match=match_text):
        checking_the_url(wrong_url)


def test_wrong_name():
    """Проверяет при неправильном вводе названия профессии"""
    with pytest.raises(TypeError, match="Название должно быть строкой"):
        validate_name(90)


@pytest.mark.parametrize(
    "job_name",
    ["СММ; менеджер", "Дизайнер--UX", 'Программист "Python"', "Аналитик/'SQL"],
)
def test_wrong_job_name(job_name):
    """Проверяет ошибку названия вакансии, при использовании неправильного символа"""
    forbidden_chars = ["'", '"', ";", "--"]
    error_message = (
        f"Название не должно содержать запрещенные символы: {', '.join(forbidden_chars)}"
    )
    with pytest.raises(ValueError, match=error_message):
        validate_name(job_name)


def random_string(length: int) -> str:
    return "".join(random.choices(string.ascii_letters, k=length))


@pytest.mark.parametrize(
    "desc, valid",
    [
        (random_string(5), False),
        (random_string(20), True),
        (random_string(500), True),
        (random_string(501), False),
    ],
)
def test_wrong_description(desc, valid):
    """Проверяет при неправильном вводе описания"""
    if valid:
        assert validate_description(desc) == desc
    else:
        with pytest.raises(
            ValueError, match="Описание должно содержать от 20 до 500 символов"
        ):
            validate_description(desc)


@pytest.mark.parametrize(
    "salary, match_text, error",
    [
        ("рабство", "Заработная плата должна быть числом", TypeError),
        (-90, f"Заработная плата не должна быть меньше 20000", ValueError),
        (150, f"Заработная плата не должна быть меньше 20000", ValueError),
        (12000000, f"Заработная плата не должна превышать 10000000", ValueError),
    ],
)
def test_wrong_salary(salary, match_text, error):
    """Проверяет при неправильном вводе зарплаты"""
    with pytest.raises(error, match=match_text):
        validate_salary(salary)