
## API для блог-платформы с возможностью создания постов, комментариев, тегов и аутентификацией пользователей

## Функциональность:

1. Регистрация пользователя
2. Авторизация(получение токена)
3. Выход из системы
4. Просмотр списка пользователей
5. Просмотр профиля пользователей
6. Создание поста
7. Редактирование поста
8. Удаление поста
9. Просмотр всех опубликованных постов
10. Просмотр поста по {slug}
11. Фильтрация по тегам и авторам
12. Пагинация
13. Счетчик просмотров
14. Создание комментария к посту
15. Создание ответов на комментарии
16. Просмотр комментариев к посту
17. Удаление комментария
18. Создание тегов
19. Привязка тегов к постам

## Локальный запуск
1. Клонируем репозиторий
git clone https://github.com/yarosloove/blog-platform.git
cd blog-platform

2. Создаем виртуальное окружение и активировать

python -m venv venv
venv\Scripts\activate

3. Устанавливаем зависимость

pip install -r requirements.txt

4. Создаем базу данных PostgreSQL

CREATE USER blog_user_db WITH PASSWORD 'Пароль'
CREATE DATABASE blog_platform_db OWNER blog_user_db;
GRANT ALL PRIVILEGES ON DATABASE blog_platform_db TO blog_user_db

5. Создаем файл .env и заполняем данные бд

POSTGRES_DB=
POSTGRES_USER=
POSTGRES_PASSWORD=
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

6. Применяем миграции 

alembic upgrade head

7. Запускаем сервер

uvicorn app.main:app --reload

## Запуск через Docker

1. Создаем и заполняем файл .env (как указано выше)

2. Запускаем контейнеры

docker-compose up -d

3. Применяем миграции

docker-compose exec app alembic upgrade head

4. Проверить логи

docker-compose logs -f

5. Останавливаем контейнеры

docker-compose down

# Тесты

## 1. Установить зависимости для тестов

pip install pytest pytest-asyncio httpx pytest-cov

## 2. Создадим тестовую бд

## 3. Запуск тестов
pytest tests/test_api.py::test_create_user -v,
pytest tests/test_api.py::test_register_invalid_email -v,
pytest tests/test_api.py::test_register_short_password -v,
pytest tests/test_api.py::test_login -v,
pytest tests/test_api.py::test_login_with_incorrect_password -v,
pytest tests/test_api.py::test_login_with_incorrect_username -v,
pytest tests/test_api.py::test_logout -v,
pytest tests/test_api.py::test_create_post_success -v,
pytest tests/test_api.py::test_get_post -v,
pytest tests/test_api.py::test_create_post_min_length -v,
pytest tests/test_api.py::test_delete_post -v,
pytest tests/test_api.py::test_get_nonexistent_post -v,
pytest tests/test_api.py::test_delete_post_success -v,
pytest tests/test_api.py::test_create_comment -v,
pytest tests/test_api.py::test_create_comment_without_auth -v,
pytest tests/test_api.py::test_create_reply -v,
pytest tests/test_api.py::test_create_reply_to_nonexistent -v,
pytest tests/test_api.py::test_get_comments -v,
pytest tests/test_api.py::test_delete_own_comment -v,
pytest tests/test_api.py::test_get_posts_with_pagination -v,


# Тестирование в POSTMAN

## 1. Регистрация

POST http://127.0.0.1:8000/api/register
Headers: Content-Type - application/json
Body:
{
  "username": "Yaroslav",
  "email": "user@example.com",
  "password": "password"
}

Result:
{
    "id": 1
}

## 2. Вход в аккаунт

POST http://127.0.0.1:8000/api/login/
Headers: Content-Type - application/json
Body:
{
  "username": "Yaroslav",
  "email": "user@example.com",
  "password": "password"
}

Result:
{
    "token": "67e5ff45-e0b5-4b19-b3c5-3e628fe8d5ef"
}

## 3. Выход из системы

POST http://127.0.0.1:8000/api/logout
Headers: x-token: 67e5ff45-e0b5-4b19-b3c5-3e628fe8d5ef

## 4. Создание поста

POST http://127.0.0.1:8000/api/posts
Headers: x-token: 67e5ff45-e0b5-4b19-b3c5-3e628fe8d5ef,
Content-Type: application/json

Body:
{
 "title": "string",
  "slug": "my-first-post",
  "content": "stringstringstringstringstringstringstringstringstringstringstringstringstringstringstringstringstri",
  "status": "published",
  "tag_ids": []
}

Result:
{
  "title": "string",
  "slug": "my-first-post",
  "content": "stringstringstringstringstringstringstringstringstringstringstringstringstringstringstringstringstri",
  "status": "published",
  "id": 1,
  "author_id": 1,
  "author_username": "Yaroslav",
  "created_at": "2026-02-19T01:30:44.514291",
  "updated_at": "2026-02-19T01:30:44.514291",
  "view_count": 0,
  "tags": []
}

## 5. Cписок опубликованных постов

GET http://127.0.0.1:8000/api/posts/

Result:
[
    {
        "id": 1,
        "title": "string",
        "author_username": "Yaroslav",
        "created_at": "2026-02-19T01:30:44.514291",
        "preview": "stringstringstringstringstringstringstringstringstringstringstringstringstringstringstringstringstri"
    }
]

## 6. Детальная информация о посте

GET http://127.0.0.1:8000/api/posts/my-first-post

Result:
{
    "title": "string",
    "slug": "my-first-post",
    "content": "stringstringstringstringstringstringstringstringstringstringstringstringstringstringstringstringstri",
    "status": "published",
    "id": 1,
    "author_id": 1,
    "author_username": "Yaroslav",
    "created_at": "2026-02-19T01:30:44.514291",
    "updated_at": "2026-02-19T01:41:30.022373",
    "view_count": 2,
    "tags": []
}

## 7. Обновление поста

PUT http://127.0.0.1:8000/api/posts/my-first-post
Headers: x-token: 67e5ff45-e0b5-4b19-b3c5-3e628fe8d5ef,
Content-Type: application/json

Body:{
  "title": "string",
  "content": "stringstringstringstringstringstringstringstringstringstringstringstringstringstringstringstringsaaa",
  "status": "published",
  "tag_ids": []
}

Result:
{
    "title": "string",
    "slug": "my-first-post",
    "content": "stringstringstringstringstringstringstringstringstringstringstringstringstringstringstringstringsaaa",
    "status": "published",
    "id": 1,
    "author_id": 1,
    "author_username": "Yaroslav",
    "created_at": "2026-02-19T01:30:44.514291",
    "updated_at": "2026-02-19T11:33:32.179578",
    "view_count": 3,
    "tags": []
}

## 8. Удаление поста

DELETE http://127.0.0.1:8000/api/posts/my-first-post
Headers: x-token: 67e5ff45-e0b5-4b19-b3c5-3e628fe8d5ef

Result:
{
    "message": "Пост удален"
}

## 9. Добавление комментария

POST http://127.0.0.1:8000/api/posts/my-second-post/comments/
Headers: x-token: 67e5ff45-e0b5-4b19-b3c5-3e628fe8d5ef,
Content-Type: application/json

Body:
{
  "text": "Hello",
  "parent_id": 0
}

Result:
{
    "text": "Hello",
    "id": 2,
    "post_id": 3,
    "author_id": 1,
    "author_username": "Yaroslav",
    "created_at": "2026-02-19T11:59:14.818519",
    "parent_id": null,
    "replies": []
}

## 10. Комментарии к статье
GET http://127.0.0.1:8000/api/posts/my-second-post/comments/

Result:
[
    {
        "text": "Hello",
        "id": 2,
        "post_id": 3,
        "author_id": 1,
        "author_username": "Yaroslav",
        "created_at": "2026-02-19T11:59:14.818519",
        "parent_id": null,
        "replies": []
    }
]

## 11. Удаление комментария

DELETE http://127.0.0.1:8000/api/comments/2

Headers: x-token: 67e5ff45-e0b5-4b19-b3c5-3e628fe8d5ef

Result:
{
    "message": "Комментарий удален"
}

## 12. Cписок профилей пользователей

GET http://127.0.0.1:8000/api/users/

Result:
[
    {
        "id": 1,
        "username": "Yaroslav",
        "email": "user@example.com",
        "is_active": true,
        "date_joined": "2026-02-19T00:13:48.534679"
    }
]

## 13. Профиль пользователя

GET http://127.0.0.1:8000/api/users/Yaroslav/

Result:

{
    "id": 1,
    "username": "Yaroslav",
    "email": "user@example.com",
    "is_active": true,
    "date_joined": "2026-02-19T00:13:48.534679"
}

## 14. Статьи пользователя

GET http://127.0.0.1:8000/api/users/Yaroslav/posts/

Result:

[
    {
        "id": 3,
        "title": "string",
        "author_username": "Yaroslav",
        "created_at": "2026-02-19T11:45:29.878322",
        "preview": "floatfloatfloatfloatfloatfloatfloatfloatfloatfloatfloatfloatfloatfloatfloatfloatfloatfloatfloatfloatatfloatatfloatatfloatatfloatatfloat"
    }
]
