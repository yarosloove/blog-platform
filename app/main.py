from fastapi import FastAPI
from app import models
from app import auth
from app import crud
from fastapi import HTTPException
from sqlalchemy import select, delete
from app.dependancy import SessionDependency, UserDependency, TokenDependency
from app.schemas import *
from app.lifespan import lifespan

app = FastAPI(
    title="Blog-platform API",
    lifespan=lifespan
)


@app.get("/")
def home():
    return {"data": "message"}


@app.post('/api/register/', tags=["register"], response_model=CreateUserResponse)
async def create_user(user_data: CreateUserRequest, session: SessionDependency):
    user_dict = user_data.model_dump(exclude_unset=True)
    user_dict['hashed_password'] = auth.hash_password(user_dict.pop("password"))
    user_orm_obj = models.User(**user_dict)
    await crud.add_item(session, user_orm_obj)
    return user_orm_obj.id_dict


@app.post("/api/login/", tags=["login"], response_model=LoginResponse)
async def login(login_data: LoginRequest, session: SessionDependency):
    query = select(models.User).where(models.User.username == login_data.username)
    user = await session.scalar(query)
    if user is None:
        raise HTTPException(401, "Ошибка аутентификации")
    if not auth.check_password(login_data.password, user.hashed_password):
        raise HTTPException(401, "Ошибка аутентификации")
    token = models.Token(user_id=user.id)
    await crud.add_item(session, token)
    return {"token": token.token}


@app.post('/api/logout/', tags=["logout"])
async def logout(token: TokenDependency, session: SessionDependency):
    await session.delete(token)
    await session.commit()
    return {"message": "Вы вышли из системы"}


@app.get("/api/posts/", response_model=List[PostListResponse])
async def get_post(
        session: SessionDependency,
        page: int = 1,
        tag: Optional[str] = None,
        author: Optional[str] = None
):
    query = select(models.Post).where(models.Post.status == "published")
    if author:
        query = query.join(models.User).where(models.User.username == author)

    if tag:
        query = query.join(models.PostTag).join(models.Tag).where(models.Tag.name == tag)

    page_size = 10
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await session.execute(query)
    posts = result.scalars().all()

    response = []

    for post in posts:
        author = await session.get(models.User, post.author_id)

        response.append({
            "id": post.id,
            "title": post.title,
            "author_username": author.username,
            "created_at": post.created_at,
            "preview": post.content[:200]
        })
    return response


@app.get("/api/posts/{slug}", response_model=PostResponse)
async def get_post(slug: str, session: SessionDependency):
    query = select(models.Post).where(models.Post.slug == slug)
    post = await session.scalar(query)

    if not post:
        raise HTTPException(404, "Пост не найден")

    post.view_count += 1
    await session.commit()
    await session.refresh(post)

    author = await session.get(models.User, post.author_id)

    tags_query = select(models.Tag).join(models.PostTag).where(models.PostTag.post_id == post.id)
    tags_result = await session.execute(tags_query)
    tags = tags_result.scalars().all()

    return {
        "id": post.id,
        "title": post.title,
        "slug": post.slug,
        "content": post.content,
        "status": post.status,
        "view_count": post.view_count,
        "created_at": post.created_at,
        "updated_at": post.updated_at,
        "author_id": post.author_id,
        "author_username": author.username,
        "tags": tags
    }


@app.post("/api/posts/", response_model=PostResponse, status_code=201)
async def create_post(
        post_data: PostCreate,
        user: UserDependency,
        session: SessionDependency
):
    existing = await session.scalar(
        select(models.Post).where(models.Post.slug == post_data.slug)
    )

    if existing:
        raise HTTPException(status_code=400, detail="Slug должен быть уникальным")

    post_dict = post_data.model_dump(exclude_unset=True)
    tag_ids = post_dict.pop('tag_ids', [])
    post_dict['author_id'] = user.id

    post = models.Post(**post_dict)
    session.add(post)
    await session.commit()
    await session.refresh(post)

    if tag_ids:
        for tag_id in tag_ids:
            post_tag = models.PostTag(post_id=post.id, tag_id=tag_id)
            session.add(post_tag)
        await session.commit()

    return {
        "id": post.id,
        "title": post.title,
        "slug": post.slug,
        "content": post.content,
        "status": post.status,
        "view_count": post.view_count,
        "created_at": post.created_at,
        "updated_at": post.updated_at,
        "author_id": post.author_id,
        "author_username": user.username,
    }


@app.put("/api/posts/{slug}", response_model=PostResponse)
async def update_post(
        slug: str,
        post_data: PostUpdate,
        user: UserDependency,
        session: SessionDependency
):
    query = select(models.Post).where(models.Post.slug == slug)
    result = await session.execute(query)
    post = result.scalar_one_or_none()

    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")

    if post.author_id != user.id:
        raise HTTPException(status_code=403, detail="Нельзя редактировать чужие посты")

    update_data = post_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field != 'tag_ids':
            setattr(post, field, value)

    if 'tag_ids' in update_data and update_data['tag_ids'] is not None:
        await session.execute(
            delete(models.PostTag).where(models.PostTag.post_id == post.id)
        )
        for tag_id in update_data['tag_ids']:
            tag = await session.get(models.Tag, tag_id)
            if not tag:
                raise HTTPException(400, f"Тег с id {tag_id} не существует")
            post_tag = models.PostTag(post_id=post.id, tag_id=tag_id)
            session.add(post_tag)

    await session.commit()
    await session.refresh(post)

    author = await session.get(models.User, post.author_id)

    return {
        "id": post.id,
        "title": post.title,
        "slug": post.slug,
        "content": post.content,
        "status": post.status,
        "view_count": post.view_count,
        "created_at": post.created_at,
        "updated_at": post.updated_at,
        "author_id": post.author_id,
        "author_username": author.username,
        "tags": []
    }

@app.delete("/api/posts/{slug}")
async def delete_post(
        slug: str,
        user: UserDependency,
        session: SessionDependency
):
    query = select(models.Post).where(models.Post.slug == slug)
    result = await session.execute(query)
    post = result.scalar_one_or_none()

    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")

    if post.author_id != user.id:
        raise HTTPException(status_code=403, detail="Нельзя удалять чужие посты")

    await session.delete(post)
    await session.commit()

    return {"message": "Пост удален"}


@app.get("/api/posts/{slug}/comments/", response_model=List[CommentResponse])
async def get_comments(
        slug: str,
        session: SessionDependency
):
    post_query = select(models.Post).where(models.Post.slug == slug)
    post = await session.scalar(post_query)

    if not post:
        raise HTTPException(404, "Пост не найден")

    query = select(models.Comment).where(
        models.Comment.post_id == post.id,
        models.Comment.parent_id == None
    ).order_by(models.Comment.created_at.desc())

    result = await session.execute(query)
    comments = result.scalars().all()

    response = []
    for comment in comments:
        author = await session.get(models.User, comment.author_id)

        replies_query = select(models.Comment).where(
            models.Comment.parent_id == comment.id
        ).order_by(models.Comment.created_at)

        replies_result = await session.execute(replies_query)
        replies = replies_result.scalars().all()

        replies_list = []
        for reply in replies:
            reply_author = await session.get(models.User, reply.author_id)
            replies_list.append({
                "id": reply.id,
                "text": reply.text,
                "post_id": reply.post_id,
                "author_id": reply.author_id,
                "author_username": reply_author.username,
                "created_at": reply.created_at,
                "parent_id": reply.parent_id,
                "replies": []
            })

        response.append({
            "id": comment.id,
            "text": comment.text,
            "post_id": comment.post_id,
            "author_id": comment.author_id,
            "author_username": author.username,
            "created_at": comment.created_at,
            "parent_id": comment.parent_id,
            "replies": replies_list
        })

    return response


@app.post("/api/posts/{slug}/comments/", response_model=CommentResponse, status_code=201)
async def create_comment(
        slug: str,
        comment_data: CommentCreate,
        user: UserDependency,
        session: SessionDependency
):
    post_query = select(models.Post).where(models.Post.slug == slug)
    post = await session.scalar(post_query)

    if not post:
        raise HTTPException(404, "Пост не найден")

    parent_id = comment_data.parent_id
    if parent_id == 0:
        parent_id = None

    if parent_id is not None:
        parent = await session.get(models.Comment, parent_id)
        if not parent:
            raise HTTPException(404, "Комментарий не найден")

    comment = models.Comment(
        text=comment_data.text,
        post_id=post.id,
        author_id=user.id,
        parent_id=parent_id
    )

    session.add(comment)
    await session.commit()
    await session.refresh(comment)

    author = await session.get(models.User, comment.author_id)

    return {
        "id": comment.id,
        "text": comment.text,
        "post_id": comment.post_id,
        "author_id": comment.author_id,
        "author_username": author.username,
        "created_at": comment.created_at,
        "parent_id": comment.parent_id,
        "replies": []
    }


@app.delete("/api/comments/{comment_id}/")
async def delete_comment(
        comment_id: int,
        user: UserDependency,
        session: SessionDependency
):
    comment = await session.get(models.Comment, comment_id)

    if not comment:
        raise HTTPException(404, "Комментарий не найден")

    post = await session.get(models.Post, comment.post_id)

    if comment.author_id != user.id and post.author_id != user.id:
        raise HTTPException(403, "Нельзя удалить чужой комментарий")

    await session.delete(comment)
    await session.commit()

    return {"message": "Комментарий удален"}


@app.get("/api/users/", response_model=List[UserResponse])
async def get_users(
        session: SessionDependency,
        skip: int = 0,
        limit: int = 10
):
    query = select(models.User).offset(skip).limit(limit)
    result = await session.execute(query)
    users = result.scalars().unique().all()
    return users


@app.get("/api/users/{username}/", response_model=UserResponse)
async def get_user(username: str, session: SessionDependency):
    query = select(models.User).where(models.User.username == username)
    user = await session.scalar(query)
    if not user:
        raise HTTPException(404, "Пользователь не найден")
    return user


@app.get("/api/users/{username}/posts/", response_model=List[PostListResponse])
async def get_user_posts(
        username: str,
        session: SessionDependency
):
    user_query = select(models.User).where(models.User.username == username)
    user = await session.scalar(user_query)

    if not user:
        raise HTTPException(404, "Пользователь не найден")

    query = select(models.Post).where(
        models.Post.author_id == user.id,
        models.Post.status == "published"
    )
    result = await session.execute(query)
    posts = result.scalars().all()

    return [
        {
            "id": p.id,
            "title": p.title,
            "author_username": username,
            "created_at": p.created_at,
            "preview": p.content[:200]
        }
        for p in posts
    ]
