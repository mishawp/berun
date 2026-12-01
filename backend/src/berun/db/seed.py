from datetime import UTC, datetime, timedelta

from berun.catalog import CITIES

from .connection import Connection

DEMO = (
    ("Алексей", "Плёночный фотоаппарат Olympus OM-1", "Ищу рабочий экземпляр в хорошем состоянии. Можно с объективом 50 мм.", "electronics", 25000, "Москва", "camera"),
    ("Кирилл", "Ноутбук MacBook Air M1 или M2", "Нужен в хорошем состоянии, желательно с 16 ГБ памяти и SSD от 512 ГБ.", "electronics", 70000, "Санкт-Петербург", "laptop"),
    ("Дмитрий", "Горный велосипед", "Ищу велосипед для города и лёгких поездок по пересечённой местности. Рама M или L.", "sport", 50000, "Екатеринбург", "bike"),
    ("Анастасия", "Игровая приставка PlayStation 5", "Рассматриваю б/у в хорошем состоянии. Желательно с двумя геймпадами.", "electronics", 40000, "Новосибирск", "console"),
    ("Егор", "Книги по вселенной «Ведьмак»", "Ищу полное собрание или первые три книги. Подойдёт любое издание на русском.", "hobby", 5000, "Казань", "books"),
    ("Кристина", "Квадрокоптер DJI Mini 3 Pro", "Нужен в хорошем состоянии, с комплектом аккумуляторов и зарядкой.", "electronics", 60000, "Краснодар", "drone"),
    ("Владимир", "Кожаная куртка, мужская", "Ищу чёрную косуху из натуральной кожи. Размер M–L.", "clothing", 15000, "Пермь", "jacket"),
    ("Вика", "Кроссовки New Balance 550", "Ищу оригинал 44 размера в хорошем состоянии. Предпочитаю серые или белые.", "clothing", 8000, "Воронеж", "sneakers"),
)

def seed_demo(db: Connection) -> None:
    with db.transaction():
        claimed = db.execute(
            "INSERT INTO settings VALUES ('demo-seeded') ON CONFLICT DO NOTHING"
        )
        if not claimed.rowcount:
            return
        now = datetime.now(UTC)
        for index, (name, title, description, category, budget, city, asset) in enumerate(DEMO):
            owner = db.execute(
                "INSERT INTO users(email, name) VALUES (%s, %s) RETURNING id",
                (f"seed-{asset}@demo.invalid", name),
            ).fetchone()
            db.execute(
                """INSERT INTO listings(owner_id,title,description,category,budget,city,lat,lon,demo_image,created)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (owner["id"], title, description, category, budget, city, *CITIES[city],
                 f"/assets/{asset}.webp", now - timedelta(hours=2 * (index + 1))),
            )
