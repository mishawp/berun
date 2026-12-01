import argparse
from getpass import getpass
from pathlib import Path

from psycopg.errors import UniqueViolation
from pydantic import ValidationError

from berun.auth import password_hash
from berun.db.connection import connect
from berun.db.migrate import migrate
from berun.schemas.auth import Registration


def main() -> None:
    parser = argparse.ArgumentParser(description="Управление Berun")
    commands = parser.add_subparsers(dest="command", required=True)
    admin = commands.add_parser("admin", help="Создать администратора")
    admin.add_argument("email")
    admin.add_argument("--name", default="Администратор")
    legacy = commands.add_parser("import-legacy", help="Перенести данные предыдущей версии")
    legacy.add_argument("path", type=Path)
    args = parser.parse_args()

    if args.command == "admin":
        try:
            data = Registration(email=args.email, name=args.name, password=getpass("Пароль администратора: "))
        except ValidationError:
            parser.error("Проверьте имя, email и пароль. Пароль должен содержать от 8 до 128 символов.")
        if data.email.lower().endswith("@demo.invalid"):
            parser.error("Укажите рабочий адрес.")
        hashed = password_hash(data.password)
        with connect(autocommit=True) as db:
            migrate(db)
            try:
                db.execute(
                    "INSERT INTO users(email,name,password,role) VALUES (%s,%s,%s,'admin')",
                    (data.email.lower(), data.name, hashed),
                )
            except UniqueViolation:
                parser.error("Этот email уже зарегистрирован.")
        print(f"Администратор {data.email.lower()} создан.")
        return

    from berun.db.import_legacy import import_legacy

    with connect(autocommit=True) as db:
        migrate(db)
        try:
            counts = import_legacy(db, args.path)
        except ValueError as error:
            parser.error(str(error))
    print(f"Перенесено пользователей — {counts['users']}, заявок — {counts['listings']}, "
          f"сообщений — {counts['messages']}, обращений — {counts['tickets']}.")


if __name__ == "__main__":
    main()
