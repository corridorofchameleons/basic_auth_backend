import base64
import json
from uuid import uuid4

from jose import jwt

from core.config import get_settings
from core.jwt_handler import create_access_token, create_refresh_token, verify_jwt

settings = get_settings()


def test_create_access_token(test_user):
    token = create_access_token(subject=test_user.get('sub'), role=test_user.get('role'))

    assert isinstance(token, str), 'токен не строка'
    assert len(token) > 50, 'токен коротковат'

    payload = jwt.decode(
        token,
        key=settings.secret_key,
        algorithms=[settings.algorithm],
        options={"verify_signature": False}
    )

    assert payload.get('sub') == test_user.get('sub'), 'user_id не совпадает'
    assert payload.get('role') == test_user.get('role'), 'role не совпадает'


def test_create_refresh_token(test_user):
    user_id = test_user.get('sub')

    token_str, jti = create_refresh_token(subject=user_id)

    assert isinstance(token_str, str), 'токен не строка'
    assert isinstance(jti, str), 'jti не строка'

    assert len(token_str) > 50, 'токен коротковат'

    unverified_payload = jwt.decode(
        token_str,
        key=settings.secret_key,
        algorithms=[settings.algorithm],
        options={"verify_signature": False}
    )

    assert unverified_payload.get("jti") == jti, 'jti не совпадает'


def test_verify_valid_token(valid_access_token, test_user):
    payload = verify_jwt(token=valid_access_token)

    assert payload is not None, "Функция вернула None для валидного токена"
    assert isinstance(payload, dict), "Payload должен быть словарем"

    assert payload.get('sub') == test_user.get('sub'), "ID пользователя изменился"
    assert payload.get('role') == test_user.get('role'), "Роль изменилась"


def test_verify_invalid_token(invalid_access_token):
    payload = verify_jwt(invalid_access_token)
    assert payload is None, f"Для мусорной строки результат: {payload}"


def test_verify_expired_token(expired_access_token):
    payload = verify_jwt(token=expired_access_token)

    assert payload is None, (
        f"Токен протух, но верификация вернула данные: {payload}"
    )


def test_verify_tampered_token(tampered_access_token):
    """
    Если сигнатура токена нарушена, verify должен вернуть None.
    """
    payload = verify_jwt(token=tampered_access_token)

    assert payload is None, "Подпись была подделана, но верификация вернула данные."


def test_verify_jwt_tampered_subject(valid_refresh_token):
    """
    Проверяем, что если изменить 'sub' внутри токена,
    верификация упадет из-за неверной подписи.
    """
    token_str, original_jti = valid_refresh_token

    # Ломаем токен вручную: меняем sub на другое значение
    payload_without_sig = jwt.decode(
        token_str,
        key=settings.secret_key,
        algorithms=[settings.algorithm],
        options={"verify_signature": False}
    )

    payload_without_sig['sub'] = str(uuid4())
    new_payload_str = json.dumps(payload_without_sig).encode()
    b64_payload = (
        base64.urlsafe_b64encode(new_payload_str)
        .rstrip(b"=")  # Важно! Убираем паддинг '='
        .decode('utf-8')
    )

    parts = token_str.split('.')
    header = parts[0]
    signature = parts[2]

    broken_token = f"{header}.{b64_payload}.{signature}"

    result = verify_jwt(token=broken_token)

    assert result is None, "Подпись нарушена, но токен считается валидным!"
