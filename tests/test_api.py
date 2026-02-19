import pytest
from httpx import AsyncClient, ASGITransport
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app


@pytest.mark.asyncio
async def test_create_user():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/register/", json={
            "username": "new_user",
            "email": "new_user@example.com",
            "password": "password123"
        })
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert isinstance(data["id"], int)
        assert data["id"] > 0


@pytest.mark.asyncio
async def test_register_invalid_email():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/register/", json={
            "username": "user",
            "email": "a",
            "password": "password123"
        })
        assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_short_password():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/register/", json={
            "username": "user",
            "email": "user@example.com",
            "password": '12345'
        })
        assert response.status_code == 422


@pytest.mark.asyncio
async def test_login():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/login/", json={
            "username": "new_user",
            "email": "new_user@example.com",
            "password": "password123"
        })
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert isinstance(data["token"], str)


@pytest.mark.asyncio
async def test_login_with_incorrect_password():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/login/", json={
            "username": "new_user",
            "email": "new_user@example.com",
            "password": "password1234"
        })
        assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_with_incorrect_username():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/api/login/", json={
            "username": "new_user1",
            "email": "new_user@example.com",
            "password": "password123"
        })
        assert response.status_code == 401


@pytest.mark.asyncio
async def test_logout():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post("/api/register/", json={
            "username": "user2",
            "email": "user2@example.com",
            "password": "password123"
        })
        login_success = await ac.post("/api/login/", json={
            "username": "user2",
            "email": "user2@example.com",
            "password": "password123"
        })
        token = login_success.json()["token"]

        logout_success = await ac.post("/api/logout/", headers={"x-token": token})
        assert logout_success.status_code == 200
        assert logout_success.json()["message"]


@pytest.mark.asyncio
async def test_create_post_success():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post("/api/register/", json={
            "username": "user3",
            "email": "user3@example.com",
            "password": "password123"
        })
        login_success = await ac.post("/api/login/", json={
            "username": "user3",
            "email": "user3@example.com",
            "password": "password123"
        })
        token = login_success.json()["token"]

        response = await ac.post("/api/posts/", json={
            "title": "Мой первый пост",
            "slug": "first-post6",
            "content": "Cодержание поста должно быть не менее 100 символовCодержание поста должно быть не менее 100 символов!",
            "status": "published",
            "tag_ids": []
        }, headers={"x-token": token})
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Мой первый пост"
        assert data["slug"] == "first-post6"
        assert data["status"] == "published"
        assert "id" in data
        assert "author_username" in data
        assert data["author_username"]
        assert len(data["content"]) > 100


@pytest.mark.asyncio
async def test_get_post():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/api/posts/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) != 0


@pytest.mark.asyncio
async def test_create_post_min_length():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post("/api/register/", json={
            "username": "user4",
            "email": "user4@example.com",
            "password": "password123"
        })
        login_success = await ac.post("/api/login/", json={
            "username": "user4",
            "email": "user4@example.com",
            "password": "password123"
        })
        token = login_success.json()["token"]

        response = await ac.post("/api/posts/", json={
            "title": "Мой первый пост",
            "slug": "second-post",
            "content": "Cодержание поста должно быть не менее 100 символовCодержание поста должно быть не менее 100 символо",
            "status": "published",
            "tag_ids": []
        }, headers={"x-token": token})
        assert response.status_code == 422


@pytest.mark.asyncio
async def test_delete_post_success():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post("/api/register/", json={
            "username": "user5",
            "email": "user5@example.com",
            "password": "password123"
        })
        login_success = await ac.post("/api/login/", json={
            "username": "user5",
            "email": "user5@example.com",
            "password": "password123"
        })
        token = login_success.json()["token"]

        response = await ac.post("/api/posts/", json={
            "title": "Мой первый пост",
            "slug": "test-post",
            "content": "Cодержание поста должно быть не менее 100 символовCодержание поста должно быть не менее 100 символов!!!!",
            "status": "published",
            "tag_ids": []
        }, headers={"x-token": token})

        delete_success = await ac.delete("/api/posts/test-post", headers={"x-token": token})
        assert delete_success.status_code == 200


@pytest.mark.asyncio
async def test_get_nonexistent_post():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/api/posts/no-name")

        assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_post():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post("/api/register/", json={
            "username": "user6",
            "email": "user6@example.com",
            "password": "password123"
        })
        login_success = await ac.post("/api/login/", json={
            "username": "user6",
            "email": "user6@example.com",
            "password": "password123"
        })
        token = login_success.json()["token"]

        response = await ac.post("/api/posts/", json={
            "title": "Мой пост",
            "slug": "test-one-post",
            "content": "Cодержание поста должно быть не менее 100 символовCодержание поста должно быть не менее 100 символов!!!!",
            "status": "published",
            "tag_ids": []
        }, headers={"x-token": token})

        await ac.post("/api/register/", json={
            "username": "del_user",
            "email": "del_user@example.com",
            "password": "password123"
        })

        login_success_new = await ac.post("/api/login/", json={
            "username": "del_user",
            "email": "del_user@example.com",
            "password": "password123"
        })
        token_new = login_success_new.json()["token"]

        response = await ac.delete("/api/posts/test-one-post", headers={"x-token": token_new})
        assert response.status_code == 403


@pytest.mark.asyncio
async def test_create_comment():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post("/api/register/", json={
            "username": "comment_user",
            "email": "comment_user@example.com",
            "password": "password123"
        })
        login_success = await ac.post("/api/login/", json={
            "username": "comment_user",
            "email": "comment_user@example.com",
            "password": "password123"
        })
        token = login_success.json()["token"]

        await ac.post("/api/posts/", json={
            "title": "Мой пост для комментариев",
            "slug": "test-comment-post",
            "content": "Cодержание поста должно быть не менее 100 символовCодержание поста должно быть не менее 100 символов!!!!",
            "status": "published",
            "tag_ids": []
        }, headers={"x-token": token})

        response = await ac.post("/api/posts/test-comment-post/comments/", json={
            "text": "Отличный пост!"
        }, headers={"x-token": token})

        assert response.status_code == 201
        data = response.json()
        assert data["text"] == "Отличный пост!"
        assert "id" in data
        assert data["author_username"] == "comment_user"
        assert data["parent_id"] is None


@pytest.mark.asyncio
async def test_create_comment_without_auth():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post("/api/register/", json={
            "username": "post4_author",
            "email": "post4_author@example.com",
            "password": "password123"
        })
        login_success = await ac.post("/api/login/", json={
            "username": "post4_author",
            "email": "post4_author@example.com",
            "password": "password123"
        })
        token = login_success.json()["token"]

        post_success = await ac.post("/api/posts/", json={
            "title": "Comment Post",
            "slug": "test-comm-o-post",
            "content": "Cодержание поста должно быть не менее 100 символовCодержание поста должно быть не менее 100 символов!!!!",
            "status": "published",
            "tag_ids": []
        }, headers={"x-token": token})

        response = await ac.post("/api/posts/test-comm-o-post/comments/", json={
            "text": "Комментарий без токена",
            "parent_id": None
        })

        assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_reply():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post("/api/register/", json={
            "username": "repl_user",
            "email": "repl_user@example.com",
            "password": "password123"
        })

        login_success = await ac.post("/api/login/", json={
            "username": "repl_user",
            "email": "repl_user@example.com",
            "password": "password123"
        })
        token = login_success.json()["token"]

        post_success = await ac.post("/api/posts/", json={
            "title": "Comment Post",
            "slug": "test-comm-first-post",
            "content": "Cодержание поста должно быть не менее 100 символовCодержание поста должно быть не менее 100 символов!!!!",
            "status": "published",
            "tag_ids": []
        }, headers={"x-token": token})

        user_comm = await ac.post("/api/posts/test-comm-first-post/comments/", json={
            "text": "Родительский комментарий"
        }, headers={"x-token": token})
        user_comm_id = user_comm.json()["id"]

        response = await ac.post("/api/posts/test-comm-first-post/comments/", json={
            "text": "Ответ на комментарий",
            "parent_id": user_comm_id
        }, headers={"x-token": token})

        assert response.status_code == 201
        data = response.json()
        assert data["parent_id"] == user_comm_id
        assert data["text"] == "Ответ на комментарий"


@pytest.mark.asyncio
async def test_get_posts_with_pagination():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/api/posts/?page=1")

        assert response.status_code == 200
        data = response.json()
        assert len(data) <= 10

@pytest.mark.asyncio
async def test_create_reply_to_nonexistent():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post("/api/register/", json={
            "username": "no_name",
            "email": "no_name@example.com",
            "password": "password123"
        })
        login_success = await ac.post("/api/login/", json={
            "username": "no_name",
            "email": "no_name@example.com",
            "password": "password123"
        })
        token = login_success.json()["token"]

        await ac.post("/api/posts/", json={
            "title": "Reply Post",
            "slug": "reply_post",
            "content": "Cодержание поста должно быть не менее 100 символовCодержание поста должно быть не менее 100 символов!!!!",
            "status": "published",
            "tag_ids": []
        }, headers={"x-token": token})

        response = await ac.post("/api/posts/reply_post/comments/", json={
            "text": "Ответ",
            "parent_id": 99999
        }, headers={"x-token": token})

        assert response.status_code == 404

@pytest.mark.asyncio
async def test_get_comments():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post("/api/register/", json={
            "username": "getcomments",
            "email": "getcomments@example.com",
            "password": "password123"
        })

        login_sucess = await ac.post("/api/login/", json={
            "username": "getcomments",
            "email": "getcomments@example.com",
            "password": "password123"
        })
        token = login_sucess.json()["token"]

        await ac.post("/api/posts/", json={
            "title": "Get Comments",
            "slug": "get-comments",
            "content": "Cодержание поста должно быть не менее 100 символовCодержание поста должно быть не менее 100 символов!!!!",
            "status": "published",
            "tag_ids": []
        }, headers={"x-token": token})

        for i in range(3):
            await ac.post("/api/posts/get-comments/comments/", json={
                "text": f"Комментарий {i}"
            }, headers={"x-token": token})

        response = await ac.get("/api/posts/get-comments/comments/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3

        comment = data[0]
        assert "id" in comment
        assert "text" in comment
        assert "author_username" in comment
        assert "replies" in comment

@pytest.mark.asyncio
async def test_delete_own_comment():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post("/api/register/", json={
            "username": "delete_comment",
            "email": "delete_comment@example.com",
            "password": "password123"
        })

        login_success = await ac.post("/api/login/", json={
            "username": "delete_comment",
            "email": "delete_comment@example.com",
            "password": "password123"
        })
        token = login_success.json()["token"]

        await ac.post("/api/posts/", json={
            "title": "Del Comments",
            "slug": "del-comments",
            "content": "Cодержание поста должно быть не менее 100 символовCодержание поста должно быть не менее 100 символов!!!!",
            "status": "published",
            "tag_ids": []
        }, headers={"x-token": token})

        comment_success = await ac.post("/api/posts/del-comments/comments/", json={
            "text": "Комментарий для удаления"
        }, headers={"x-token": token})
        comment_id = comment_success.json()["id"]

        response = await ac.delete(f"/api/comments/{comment_id}/", headers={"x-token": token})
        assert response.status_code == 200

