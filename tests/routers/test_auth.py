from app.middleware.auth import generate_token
from app.models.user import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

"""
正常系テスト
"""
# 【正常系】ユーザーの新規登録 (POST /api/v1/auth/register)
def test_register(client, db_session):
    # Arrange
    register_user_profile = {
        "username": "testuser",
        "display_name": "test_display_name",
        "email": "test@example.com",
        "password": "testpassword"
    }
    
    # Act
    response = client.post(
        "/api/v1/auth/register",
        json=register_user_profile
    )    
    
    # Assert：ステータスとレスポンスの確認
    assert response.status_code == 201
    data = response.json()["data"]
    assert data["token"] 
    assert data["user"]["id"] is not None # arrangeでuserインスタンスを定義していないので==での比較ではなく存在確認のみ
    assert data["user"]["username"] == register_user_profile["username"]
    assert data["user"]["display_name"] == register_user_profile["display_name"]
    assert data["user"]["email"] == register_user_profile["email"]

    # Assert：DBにユーザーが作成されたことを確認
    saved_user = db_session.query(User).filter_by(
            username=register_user_profile["username"]
        ).one_or_none()
    assert saved_user is not None
    assert saved_user.username == register_user_profile["username"]
    assert saved_user.display_name == register_user_profile["display_name"]
    assert saved_user.email == register_user_profile["email"]


# 【正常系】ユーザーログイン (POST /api/v1/auth/login)
def test_login(client, db_session):
    # Arrange
    password = "test-password"
    user = User(
        username="testuser",
        display_name="test_display_name",
        email="test@example.com",
        password_hash=pwd_context.hash(password) # ハッシュ化済のpwのsaltを使ってリクエスト時のパスワードをbcrypt計算するため、ハッシュ化した状態でDB側に保存する必要がある
    )
    db_session.add(user)
    db_session.commit()
    
    # Act
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user.email,
            "password": password
        }
    )
    
    # Assert
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["token"]
    assert data["user"]["id"] == user.id
    assert data["user"]["username"] == user.username
    assert data["user"]["display_name"] == user.display_name
    assert data["user"]["email"] == user.email


# 【正常系】Myプロフィール取得 (GET /api/v1/auth/me)
def test_get_my_profile(client, db_session):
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
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Assert
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["id"] == user.id
    assert data["username"] == user.username
    assert data["display_name"] == user.display_name
    assert data["email"] == user.email