from services.security import hash_password, verify_password


def test_password_hashing():
    password = "super_secret_password!"
    hashed = hash_password(password)

    assert hashed != password

    assert verify_password(password, hashed) is True