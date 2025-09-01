import random
import string

import psycopg2
import pytest

from config import config
from src.utils import validate_description, validate_id, validate_name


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


def test_the_existence_of_a_company_table(
    test_db_connection, create_tables, fill_test_data
):
    """Проверяет существование таблицы компаний, а также наличие нужных колонок"""
    cursor = test_db_connection.cursor()
    cursor.execute(
        "SELECT column_name, data_type "
        "FROM information_schema.columns "
        "WHERE table_name = 'companies' "
        "ORDER BY ordinal_position"
    )
    result = cursor.fetchall()
    expected = [
        ("company_id", "integer"),
        ("hh_id", "integer"),
        ("name", "character varying"),
        ("url", "character varying"),
    ]
    assert result == expected
    expected_columns = ["company_id", "hh_id", "name", "url"]
    columns = [col[0] for col in result]
    assert columns == expected_columns


def test_add_and_delete_company(test_db_connection, create_tables, fill_test_data):
    """Проверяет добавление и удаление компании"""
    cursor = test_db_connection.cursor()

    cursor.execute(
        """
        INSERT INTO companies (hh_id, name, url)
        VALUES (%s, %s, %s)
        RETURNING company_id
        """,
        (9999, "Маркет", "https://market.ru"),
    )
    new_id = cursor.fetchone()[0]
    test_db_connection.commit()

    cursor.execute("SELECT name FROM companies WHERE company_id = %s", (new_id,))
    result = cursor.fetchone()
    assert result == ("Маркет",)

    cursor.execute("DELETE FROM companies WHERE company_id = %s", (new_id,))
    test_db_connection.commit()

    cursor.execute("SELECT COUNT(*) FROM companies WHERE company_id = %s", (new_id,))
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


@pytest.mark.parametrize("comp", ["Воронежецкий", "Бредовка"])
def test_correct_name(comp):
    """Проверяет правильный ввод названия компании"""
    result = validate_name(comp)
    assert result == comp


@pytest.mark.parametrize("comp", [{"Дикт": "словарь"}, ("Лист", "список"), 1234])
def test_wrong_name(comp):
    """Проверяет неправильный ввод названия компании"""
    with pytest.raises(TypeError, match="Название должно быть строкой"):
        validate_name(comp)


@pytest.mark.parametrize(
    "company_name",
    ["Ром; мьюзик", "Варец--Крутец", 'Геометрия "Гоша"', "Аналитик/'SQL"],
)
def test_wrong_company_name(company_name):
    """Проверяет ошибку названия компании, при использовании неправильного символа"""
    forbidden_chars = ["'", '"', ";", "--"]
    error_message = f"Название не должно содержать запрещенные символы: {', '.join(forbidden_chars)}"
    with pytest.raises(ValueError, match=error_message):
        validate_name(company_name)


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
    """Проверяет неправильное количество символов в описании"""
    if valid:
        assert validate_description(desc) == desc
    else:
        with pytest.raises(
            ValueError, match="Описание должно содержать от 20 до 500 символов"
        ):
            validate_description(desc)


@pytest.mark.parametrize("desc", [{"Дикт": "словарь"}, ("Лист", "список"), 1234])
def test_wrong_type_description(desc):
    """Проверяет ответ при неправильном типе описания"""
    with pytest.raises(TypeError, match="Описание должно быть строкой"):
        validate_description(desc)
