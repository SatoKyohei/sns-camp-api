from app.middleware.auth import generate_token
from app.models.post import Post
from app.models.user import User
from app.models.follow import Follow


"""
正常系
"""
# 【正常系】ユーザープロフィールを取得（GET /api/v1/users/{username}）
def test_get_user_profile(client, db_session):
    # Arrange
    user = User(
        username="testuser",
        display_name="test_display_name",
        email="test@example.com",
        password_hash="test-hash"
    )
    db_session.add(user)
    db_session.commit()
    
    token = generate_token(user_id=user.id, username=user.username)
    
    # Act
    response = client.get(
        f"/api/v1/users/{user.username}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Assert
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["id"] == user.id
    assert data["username"] == user.username
    assert data["display_name"] == user.display_name
    assert data["followers_count"] == 0
    assert data["following_count"] == 0
    assert data["is_following"] is False


# 【正常系】特定ユーザーの投稿を取得（GET /api/v1/users/{username}/posts）
def test_get_user_posts(client, db_session):
    # Arrange
    user = User(
        username="testuser",
        display_name="test_display_name",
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
        f"/api/v1/users/{user.username}/posts",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Assert
    assert response.status_code == 200
    data = response.json()["data"]
    assert len(data) == 1
    post_data = data[0]
    assert post_data["id"] == post.id
    assert post_data["user_id"] == post.user_id
    assert post_data["content"] == post.content
    assert post_data["username"] == user.username
    assert post_data["like_count"] == 0
    assert post_data["is_liked"] is False


# 【正常系】特定ユーザーをフォロー（POST /api/v1/users/{username}/follow）
def test_follow_user(client, db_session):
    # Arrange
    user1 = User(
        username="testuser1",
        display_name="test_display_name1",
        email="test1@example.com",
        password_hash="test-hash1"
    )
    db_session.add(user1)
    
    user2 = User(
        username="testuser2",
        display_name="test_display_name2",
        email="test2@example.com",
        password_hash="test-hash2"
    )
    db_session.add(user2)
    db_session.commit()
    
    token = generate_token(user_id=user1.id, username=user1.username)
    
    # Act
    response = client.post(
        f"/api/v1/users/{user2.username}/follow",
        headers={"Authorization": f"Bearer {token}"}
    )    
    
    # Assert：ステータスとレスポンスの確認
    assert response.status_code == 201
    data = response.json()["data"]
    assert data["message"] == "フォローしました"
    
    # Assert：DBにフォローが保存されたことを確認
    follow = db_session.query(Follow).filter_by(
        follower_id=user1.id,
        following_id=user2.id
    ).one_or_none()
    assert follow is not None


# 【正常系】特定ユーザーのフォローを解除（DELETE /api/v1/users/{username}/follow）
def test_unfollow_user(client, db_session):
    # Arrange
    user1 = User(
        username="testuser1",
        display_name="test_display_name1",
        email="test1@example.com",
        password_hash="test-hash1"
    )
    db_session.add(user1)
    
    user2 = User(
        username="testuser2",
        display_name="test_display_name2",
        email="test2@example.com",
        password_hash="test-hash2"
    )
    db_session.add(user2)
    db_session.flush()
    
    follow = Follow(
        follower_id=user1.id,
        following_id=user2.id
    )
    db_session.add(follow)
    db_session.commit()
    
    token = generate_token(user_id=user1.id, username=user1.username)
    
    # Act
    response = client.delete(
        f"/api/v1/users/{user2.username}/follow",
        headers={"Authorization": f"Bearer {token}"}
    )    
    
    # Assert：ステータスとレスポンスの確認
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["message"] == "フォローを解除しました"
    
    # Assert：DBのフォローが存在しないことを確認
    deleted_follow = db_session.query(Follow).filter_by(
        follower_id=user1.id,
        following_id=user2.id
    ).one_or_none()
    assert deleted_follow is None    


# 【正常系】特定ユーザーのフォロワーを取得（GET /api/v1/users/{username}/followers）
def test_get_followers(client, db_session):
    # Arrange
    user1 = User(
        username="testuser1",
        display_name="test_display_name1",
        email="test1@example.com",
        password_hash="test-hash1"
    )
    db_session.add(user1)
    
    user2 = User(
        username="testuser2",
        display_name="test_display_name2",
        email="test2@example.com",
        password_hash="test-hash2"
    )
    db_session.add(user2)
    db_session.flush()
    
    follow = Follow(
        follower_id=user1.id,
        following_id=user2.id
    )
    db_session.add(follow)
    db_session.commit()
    
    token = generate_token(user_id=user1.id, username=user1.username)
    
    # Act
    response = client.get(
        f"/api/v1/users/{user2.username}/followers",
        headers={"Authorization": f"Bearer {token}"}
    )    
    
    # Assert
    assert response.status_code == 200
    data = response.json()["data"]
    assert len(data) == 1
    follower_data = data[0]
    assert follower_data["id"] == user1.id
    assert follower_data["username"] == user1.username
    assert follower_data["email"] == user1.email
    assert follower_data["display_name"] == user1.display_name

    

# 【正常系】特定ユーザーのフォロー中ユーザーを取得（GET /api/v1/users/{username}/following）
def test_get_following(client, db_session):
    # Arrange
    user1 = User(
        username="testuser1",
        display_name="test_display_name1",
        email="test1@example.com",
        password_hash="test-hash1"
    )
    db_session.add(user1)
    
    user2 = User(
        username="testuser2",
        display_name="test_display_name2",
        email="test2@example.com",
        password_hash="test-hash2"
    )
    db_session.add(user2)
    db_session.flush()
    
    follow = Follow(
        follower_id=user1.id,
        following_id=user2.id
    )
    db_session.add(follow)
    db_session.commit()
    
    token = generate_token(user_id=user1.id, username=user1.username)
    
    # Act
    response = client.get(
        f"/api/v1/users/{user1.username}/following",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Assert
    assert response.status_code == 200
    data = response.json()["data"]
    assert len(data) == 1
    following_data = data[0]
    assert following_data["id"] == user2.id
    assert following_data["username"] == user2.username
    assert following_data["email"] == user2.email
    assert following_data["display_name"] == user2.display_name