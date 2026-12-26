from app.middleware.auth import generate_token
from app.models.like import Like
from app.models.post import Post
from app.models.user import User


"""
正常系テスト
"""
# 【正常系】Likeの作成 (POST /api/v1/posts/{post_id}/like)
def test_create_like(client, db_session):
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
    
    post = Post(
        user_id=user1.id,
        content="テスト投稿です"
    )
    db_session.add(post)
    db_session.commit()
    
    token = generate_token(user_id=user2.id, username=user2.username)
    
    # Act
    response = client.post(
        f"/api/v1/posts/{post.id}/like",
        headers={"Authorization": f"Bearer {token}"},
    )
    
    # Assert：ステータスとレスポンスの確認
    assert response.status_code == 201
    data = response.json()["data"]
    assert data["message"] == "いいねしました"
    assert data["like_count"] == 1
    
    # Assert：DBにlikeが作成されたことを確認
    saved_like = db_session.query(Like).filter_by(
        user_id=user2.id,
        post_id=post.id
    ).one_or_none()
    assert saved_like is not None


# 【正常系】Likeの削除 (DELETE /api/v1/posts/{post_id}/like)
def test_delete_like(client, db_session):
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
    
    post = Post(
        user_id=user1.id,
        content="テスト投稿です"
    )
    db_session.add(post)
    db_session.flush()
    
    like = Like(
        user_id=user2.id,
        post_id=post.id
    )
    db_session.add(like)
    db_session.commit()
    
    token = generate_token(user_id=user2.id, username=user2.username)
    
    # Act
    response = client.delete(
        f"/api/v1/posts/{post.id}/like",
        headers={"Authorization": f"Bearer {token}"},
    )
    
    # Assert：ステータスとレスポンスの確認
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["message"] == "いいねを解除しました"
    assert data["like_count"] == 0
    
    # Assert：DBからlikeが削除されたことを確認
    deleted_like = db_session.query(Like).filter_by(
        user_id=user2.id,
        post_id=post.id
    ).one_or_none()
    assert deleted_like is None