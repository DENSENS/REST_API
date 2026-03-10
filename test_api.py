import requests

HOST = "http://93.77.182.85:8000"

def test_full_workflow():
    # 1. Создаем новый объект
    resp = requests.post(f"{HOST}/submitData", json={
        "latitude": 55,
        "longitude": 37,
        "height": 1500,
        "title": "Автотестовая точка",
        "user": {
            "name": "Тест Тестович",
            "email": "auto@test.com",
            "phone": "900"
        },
        "images": [
            {"img_url": "http://test/test.jpg", "title": "Фото"}
        ]
    })
    assert resp.status_code == 200, f"Ошибка добавления, код {resp.status_code}"
    obj_id = resp.json().get("id")
    assert obj_id is not None, "Отсутствует id в ответе"

    # 2. Получаем объект по id
    resp2 = requests.get(f"{HOST}/submitData/{obj_id}")
    assert resp2.status_code == 200
    data = resp2.json()
    assert data["title"] == "Автотестовая точка"

    # 3. Обновляем статус (например, на 'pending')
    resp3 = requests.patch(f"{HOST}/submitData/{obj_id}/status", json={"status": "pending"})
    assert resp3.status_code == 200
    assert resp3.json().get("state") == 1, "Ошибка при смене статуса"

    # 4. Проверяем, что статус реально обновился
    resp4 = requests.get(f"{HOST}/submitData/{obj_id}")
    assert resp4.status_code == 200
    assert resp4.json().get("status") == "pending"

if __name__ == "__main__":
    test_full_workflow()
    print("Все тесты прошли успешно!")
