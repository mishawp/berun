from concurrent.futures import ThreadPoolExecutor

from berun.auth import password_hash
from berun.db.connection import connect


def register(client, name):
    response = client.post("/api/register", json={"name": name, "email": f"{name}@example.org", "password": "test-password"})
    assert response.status_code == 201, response.text
    return response.json()


def publish(client):
    response = client.post("/api/listings", json={
        "title": "Плёночный фотоаппарат",
        "description": "Ищу рабочий экземпляр в хорошем состоянии.",
        "category": "electronics",
        "budget": 25000,
        "city": "Москва",
        "phone": "+7 900 000-00-00",
    })
    assert response.status_code == 201, response.text
    return response.json()["id"]


def test_marketplace_permissions_and_chat(clients):
    buyer, seller, stranger = (clients() for _ in range(3))
    register(buyer, "buyer")
    register(seller, "seller")
    item_id = publish(buyer)
    item = f"/api/listings/{item_id}"
    listing = stranger.get(item).json()
    assert listing["has_phone"] and "phone" not in listing
    assert [listing["id"]] == [
        result["id"] for result in stranger.get("/api/listings", params={"q": "КАМЕРА", "city": "Москва"}).json()["items"]
    ]
    assert stranger.get(item + "/phone").status_code == 401
    assert seller.get(item + "/phone").json()["phone"] == "+7 900 000-00-00"
    assert seller.put(f"/api/favorites/{item_id}").json()["saved"]
    assert seller.get("/api/listings?scope=saved").json()["total"] == 1

    offer = {"price": 22000, "body": "Могу встретиться завтра."}
    assert buyer.post(item + "/offers", json=offer).status_code == 409
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(lambda _: seller.post(item + "/offers", json=offer), range(2)))
    assert all(response.status_code == 201 for response in results), [response.text for response in results]
    assert results[0].json() == results[1].json()
    chat = f"/api/chats/{results[0].json()['id']}"
    register(stranger, "stranger")
    assert stranger.get(chat).status_code == 404
    assert buyer.get("/api/unread").json() == {"count": 2}
    assert buyer.post(chat + "/read").json() == {"unread": 0}
    assert buyer.post(chat + "/messages", json={"body": "Подходит."}).status_code == 201
    assert seller.get(chat).json()["messages"][-1]["body"] == "Подходит."

    assert buyer.patch(item + "/status", json={"status": "closed"}).status_code == 200
    assert stranger.get("/api/listings").json()["total"] == 0
    assert seller.post(item + "/offers", json=offer).status_code == 409


def test_support_and_moderation(clients):
    buyer, reporter, moderator = (clients() for _ in range(3))
    register(buyer, "buyer")
    register(reporter, "reporter")
    item_id = publish(buyer)
    with connect(autocommit=True) as db:
        db.execute(
            "INSERT INTO users(email, name, password, role) VALUES (%s, 'Модератор', %s, 'admin')",
            ("staff@example.org", password_hash("test-password")),
        )
    assert moderator.post("/api/login", json={"email":"staff@example.org", "password":"test-password"}).status_code == 200
    ticket = reporter.post("/api/tickets", json={"listing_id":item_id, "subject":"Жалоба на заявку", "body":"Проверьте описание."})
    assert ticket.status_code == 201
    ticket_id = ticket.json()["id"]
    assert buyer.get(f"/api/tickets/{ticket_id}").status_code == 404
    assert reporter.get("/api/tickets?all_users=true").status_code == 403
    assert moderator.get("/api/tickets?all_users=true").json()[0]["id"] == ticket_id
    assert moderator.post(f"/api/tickets/{ticket_id}/messages", json={"body":"Заявка проверена."}).status_code == 201
    assert moderator.patch(f"/api/admin/tickets/{ticket_id}", json={"status":"closed"}).status_code == 200
    assert reporter.get(f"/api/tickets/{ticket_id}").json()["messages"][-1]["body"] == "Заявка проверена."
    assert reporter.post(f"/api/tickets/{ticket_id}/messages", json={"body":"Спасибо."}).status_code == 409
    assert moderator.patch(f"/api/admin/listings/{item_id}", json={"status":"hidden"}).status_code == 200
    assert reporter.get(f"/api/listings/{item_id}").status_code == 404
    assert buyer.get(f"/api/listings/{item_id}").json()["status"] == "hidden"
