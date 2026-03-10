# API для учета перевалов

## Описание
Это REST API предназначено для учета информации о перевалах: добавление, получение, редактирование и смена статуса модерации.

Вся документация, тесты и примеры вызовов доступны ниже.

## Документация
Перейдите по адресу и пользуйтесь Swagger:
[http://93.77.182.85:8000/docs](http://93.77.182.85:8000/docs)

Там можно тестировать все методы вручную.

## Примеры curl-команд для ручного тестирования

#
## 1. Добавление нового перевала
curl -X POST http://93.77.182.85:8000/submitData
-H “Content-Type: application/json,
-d
{
  "latitude": 0,
  "longitude": 0,
  "height": 0,
  "title": "string",
  "user": {
    "name": "Иванов Иван Иванович",
    "email": "ivanov@mail.ru",
    "phone": "+7 900 000 00 00"
  },
  "images": [
    {
      "img_url": "string",
      "title": "Фото1"
    }
  ]
}

### 2. Получение данных по id (например, 1)
curl -X 'GET' \
  'http://93.77.182.85:8000/submitData/1' \
  -H 'accept: application/json'

### 3. Обновление статуса (в модерации)
curl -X 'PATCH' \
  'http://93.77.182.85:8000/submitData/1/status' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "status": "new"
}'

### 4. Получение всех переводов пользователя по email
curl -X 'GET' \
  'http://93.77.182.85:8000/submitData/?user__email=ivanov%40%40example.com' \
  -H 'accept: application/json'
