def test_create_user(client):
    """Test creating a new user"""
    response = client.post(
        "/users/",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "full_name": "Test User"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["username"] == "testuser"
    assert data["full_name"] == "Test User"
    assert "id" in data
    assert data["is_active"] is True


def test_create_user_duplicate_email(client):
    """Test creating user with duplicate email fails"""
    user_data = {
        "email": "test@example.com",
        "username": "testuser",
    }
    # Create first user
    client.post("/users/", json=user_data)

    # Try to create user with same email
    response = client.post(
        "/users/",
        json={
            "email": "test@example.com",
            "username": "different",
        }
    )
    assert response.status_code == 409
    assert "Email already registered" in response.json()["detail"]


def test_read_users(client):
    """Test listing users"""
    # Create some users
    client.post("/users/", json={"email": "user1@example.com", "username": "user1"})
    client.post("/users/", json={"email": "user2@example.com", "username": "user2"})

    response = client.get("/users/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 2


def test_read_user(client):
    """Test getting a single user"""
    # Create user
    create_response = client.post(
        "/users/",
        json={"email": "test@example.com", "username": "testuser"}
    )
    user_id = create_response.json()["id"]

    # Get user
    response = client.get(f"/users/{user_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == user_id
    assert data["email"] == "test@example.com"


def test_read_user_not_found(client):
    """Test getting non-existent user returns 404"""
    response = client.get("/users/99999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_update_user(client):
    """Test updating a user"""
    # Create user
    create_response = client.post(
        "/users/",
        json={"email": "test@example.com", "username": "testuser"}
    )
    user_id = create_response.json()["id"]

    # Update user
    response = client.put(
        f"/users/{user_id}",
        json={"full_name": "Updated Name"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Updated Name"
    assert data["email"] == "test@example.com"  # Unchanged


def test_update_user_not_found(client):
    """Test updating non-existent user returns 404"""
    response = client.put(
        "/users/99999",
        json={"full_name": "Test"}
    )
    assert response.status_code == 404


def test_delete_user(client):
    """Test deleting a user"""
    # Create user
    create_response = client.post(
        "/users/",
        json={"email": "test@example.com", "username": "testuser"}
    )
    user_id = create_response.json()["id"]

    # Delete user
    response = client.delete(f"/users/{user_id}")
    assert response.status_code == 204

    # Verify user is deleted
    get_response = client.get(f"/users/{user_id}")
    assert get_response.status_code == 404


def test_delete_user_not_found(client):
    """Test deleting non-existent user returns 404"""
    response = client.delete("/users/99999")
    assert response.status_code == 404


def test_user_crud_flow(client):
    """Test complete CRUD flow"""
    # CREATE
    create_response = client.post(
        "/users/",
        json={
            "email": "flow@example.com",
            "username": "flowuser",
            "full_name": "Flow User"
        }
    )
    assert create_response.status_code == 201
    user_id = create_response.json()["id"]

    # READ
    read_response = client.get(f"/users/{user_id}")
    assert read_response.status_code == 200
    assert read_response.json()["username"] == "flowuser"

    # UPDATE
    update_response = client.put(
        f"/users/{user_id}",
        json={"full_name": "Updated Flow User"}
    )
    assert update_response.status_code == 200
    assert update_response.json()["full_name"] == "Updated Flow User"

    # DELETE
    delete_response = client.delete(f"/users/{user_id}")
    assert delete_response.status_code == 204

    # VERIFY DELETE
    verify_response = client.get(f"/users/{user_id}")
    assert verify_response.status_code == 404
