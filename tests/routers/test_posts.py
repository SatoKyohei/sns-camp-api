from app.middleware.auth import generate_token
from app.models.post import Post
from app.models.user import User

"""
正常系テスト
"""
# 【正常系】投稿の作成 (POST /api/v1/posts)
def test_create_post(client, db_session):
    # Arrange
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash="test-hash",
    )
    db_session.add(user)
    db_session.commit()
    
    token = generate_token(user_id=user.id, username=user.username)
    
    # Act    
    response = client.post(
        "/api/v1/posts",
        headers={"Authorization": f"Bearer {token}"},
        json={"content": "テスト投稿です"}
    )
    
    # Assert： ステータスとレスポンスの確認
    assert response.status_code == 201
    data =  response.json()["data"]
    assert data["user_id"] == user.id
    assert data["content"] == "テスト投稿です"
    assert data["username"] == user.username
    assert data["like_count"] == 0
    assert data["is_liked"] is False
    
    # Assert： 投稿がテスト用DBに保存されたことを確認
    saved_post = db_session.query(Post).filter(Post.id == data["id"]).one_or_none()
    assert saved_post is not None
    assert saved_post.content == "テスト投稿です"


# 【正常系】特定ユーザー/投稿の取得 (GET /api/v1/posts/{post_id})
def test_get_post(client, db_session):
    # Arrange
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash="test-hash"
    )
    db_session.add(user)
    db_session.flush()
    
    post = Post(
        user_id=user.id,
        content="テスト投稿"
    )
    db_session.add(post)
    db_session.commit()
    
    token = generate_token(user_id=user.id, username=user.username)
    
    # Act
    response = client.get(
        f"/api/v1/posts/{post.id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    
    # Assert
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["id"] == 1
    assert data["content"] == "テスト投稿"
    assert data["username"] == "testuser"


# 【正常系】投稿の更新 (PUT /api/v1/posts/{post_id})
def test_update_post(client, db_session):
    # Arrange
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash="test-hash"
    )
    db_session.add(user)
    db_session.flush()
    
    post = Post(
        user_id=user.id,
        content="テスト投稿1"
    )
    db_session.add(post)
    db_session.commit()
    
    token = generate_token(user_id=user.id, username=user.username)
    
    # Act 
    response = client.put(
        f"/api/v1/posts/{post.id}",
        headers={"Authorization": f"Bearer {token}"},
        json={"content": "テスト投稿2"}
    )
    
    # Assert：ステータスとレスポンスの確認
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["id"] == post.id
    assert data["user_id"] == user.id
    assert data["content"] == "テスト投稿2"
    
    # Assert：DBに更新が保存されたことを確認
    db_session.refresh(post)
    assert post.user_id == user.id
    assert post.content == "テスト投稿2"
    

# 【正常系】投稿の削除 (DELETE /api/v1/posts/{post_id})
def test_delete_post(client, db_session):
    # Arrange
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash="test-hash"
    )
    db_session.add(user)
    db_session.flush()
    
    post = Post(
        user_id=user.id,
        content="テスト投稿です"
    )
    db_session.add(post)
    db_session.commit()
    
    token = generate_token(user_id=user.id, username=user.username)
    
    # Act
    response = client.delete(
        f"/api/v1/posts/{post.id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Assert：ステータスとレスポンスの確認
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["message"] == "投稿を削除しました"
    
    # Assert：DBから投稿が削除されたことを確認
    deleted_post = db_session.query(Post).filter(Post.id == post.id).one_or_none()
    assert deleted_post is None


# 【正常系】パブリックタイムラインから取得 (GET /api/v1/public-timeline)
def test_get_public_timeline(client):
    # Act
    response = client.get("/api/v1/public-timeline")
    
    # Assert
    assert response.status_code == 200
    assert response.json() == {"data": []}



# 【正常系】タイムラインから取得 (GET /api/v1/timeline)
def test_get_timeline(client, db_session):
    # Arrange
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash="test-hash"
    )
    db_session.add(user)
    db_session.flush()
    
    post = Post(
        user_id=user.id,
        content="テスト投稿です"
    )
    db_session.add(post)
    db_session.commit()
    
    token = generate_token(user_id=user.id, username=user.username)
    
    # Act
    response = client.get(
        "/api/v1/timeline",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Assert：ステータスとレスポンスの確認
    assert response.status_code == 200
    data = response.json()["data"]
    assert len(data) == 1
    
    timeline_post = data[0]
    assert timeline_post["id"] == post.id
    assert timeline_post["user_id"] == post.user_id
    assert timeline_post["username"] == "testuser"
    assert timeline_post["content"] == "テスト投稿です"
    assert timeline_post["like_count"] == 0
    assert timeline_post["is_liked"] is False   
    