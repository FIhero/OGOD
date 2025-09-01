from src.api import HHAPI
from src.db_inserter import save_company_and_vacancies
from src.db_manager import DBManager
from src.init_db import create_tables


def main():
    """Основная функция проекта"""
    print("Проверка и создание таблиц БД...")
    create_tables()

    api = HHAPI()
    db = DBManager()


    company_ids = [
        15478,
        1740,
        3529,
        4181,
        80,
        1057,
        2180,
        2736,
        1122462,
        1037176
    ]

    print("Сохраняем данные в БД...")
    for company_id in company_ids:
        save_company_and_vacancies(company_id)

    # Интерфейс пользователя
    while True:
        print("\n=== Меню ===")
        print("1. Статистика по компаниям")
        print("2. Все вакансии")
        print("3. Средняя зарплата")
        print("4. Вакансии с высокой зарплатой")
        print("5. Поиск вакансий")
        print("0. Выход")

        choice = input("Выберите пункт: ")

        if choice == "1":
            print("\nКоличество вакансий по компаниям:")
            stats = db.get_companies_and_vacancies_count()
            for company, count in stats:
                print(f"    {company}: {count} вакансий")

        elif choice == "2":
            print("\nВсе вакансии:")
            vacancies = db.get_all_vacancies()
            for vac in vacancies[:10]:
                print(f"   {vac[0]} - {vac[1]} - {vac[2]} {vac[4]}")

        elif choice == "3":
            avg_salary = db.get_avg_salary()
            print(f"\nСредняя заработная плата - {avg_salary:.2f} RUR")

        elif choice == "4":
            print(f"\nВакансий с заработной платой выше средней:")
            highers_salary = db.get_vacancies_with_higher_salary()
            for higher_salary in highers_salary[:5]:
                print(f"   {higher_salary[3]} - {higher_salary[4]} {higher_salary[6]}")

        elif choice == "5":
            keyword = (input("Введите запрос:"))
            search = db.get_vacancies_with_keyword(keyword)

            if search:
                print(f"\nНайдено {len(search)} вакансий:")
                for vac in search[:10]:
                    print(f"   {vac[3]} - {vac[4]} {vac[6]}")
            else:
                print("\nВакансий не найдено")

        elif choice == "0":
            break

        else:
            print("Выберете из предложенного списка цифру")


if __name__ == "__main__":
    main()