import psycopg2

from config import config


def validate_id(entity_id):
    """Проверяет ID на тип и диапазон"""
    if not isinstance(entity_id, int):
        raise TypeError("ID должен быть числом")
    if not (1000 <= entity_id <= 9999):
        raise ValueError("ID должен быть 4-значным числом")
    return entity_id


def validate_description(description):
    """Проверяет описание на длину"""
    if not isinstance(description, str):
        raise TypeError("Описание должно быть строкой")
    if not (20 <= len(description) <= 500):
        raise ValueError("Описание должно содержать от 20 до 500 символов")
    return description


def validate_name(name):
    """Проверяет название на запрещенные символы"""
    if not isinstance(name, str):
        raise TypeError("Название должно быть строкой")

    forbidden_chars = ["'", '"', ";", "--"]
    for char in forbidden_chars:
        if char in name:
            raise ValueError(
                f"Название не должно содержать запрещенные символы: {', '.join(forbidden_chars)}"
            )
    return name


def validate_salary(salary):
    """Проверяет заработную плату на тип, не ниже МРОТ, не выше 10 млн"""
    min_salary = 20000  # МРОТ
    max_salary = 10000000  # максимально допустимое значение

    if not isinstance(salary, (int, float)):
        raise TypeError("Заработная плата должна быть числом")

    if salary < min_salary:
        raise ValueError(f"Заработная плата не должна быть меньше {min_salary}")

    if salary > max_salary:
        raise ValueError(f"Заработная плата не должна превышать {max_salary}")

    return salary


def checking_the_url(url):
    """Проверяет ссылку на валидность"""
    if not isinstance(url, str):
        raise TypeError("Ссылка должна быть строкой")
    if not url:
        raise ValueError("Ссылка не может быть пустой")
    if not url.startswith(("http://", "https://")):
        raise ValueError("Ссылка должна начинаться с http:// или https://")
    return url


def checking_the_company_id(company_id, conn=None, db_params=None):
    """Проверяет существование компании по ID"""
    validate_id(company_id)

    should_close = False
    if conn is None:
        if db_params is not None:
            db_params = config()
            conn = psycopg2.connect(
                dbname=db_params['database'],
                user=db_params['user'],
                password=db_params['password'],
                host=db_params['host'],
                port=db_params['port']
            )
            should_close = True

    try:
        cur = conn.cursor()
        cur.execute("SELECT name FROM companies WHERE hh_id = %s", (company_id,))
        result = cur.fetchone()
        if result:
            return result is not None
        else:
            raise ValueError(f"Компания с ID {company_id} не существует")
    except Exception as e:
            if isinstance(e, ValueError):
                raise e
            else:
                raise Exception(f"Ошибка при проверке компании: {e}")
    finally:
        if should_close:
            conn.close()
