import pytest
from httpx import AsyncClient, ASGITransport
from fastapi import status
from sqlmodel import select

from main import app
from models.user import User


@pytest.mark.anyio
async def test_register(db_session):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://testserver') as client:
        valid_data = {
            'email': 'test@example.com',
            'password': 'password123'
        }

        invalid_credentials = {
            'email': 'test@example.com',
            'password': 'password234'
        }


        response = await client.post('/auth/register', json=valid_data)
        assert response.status_code == 201

        result = await db_session.exec(select(User).where(User.email == "test@example.com"))
        user_in_db = result.first()
        assert user_in_db is not None

        response = await client.post('/auth/login', json=invalid_credentials)
        assert response.status_code == 401

        response = await client.post("/auth/login", json=valid_data)
        assert response.status_code == 200

        json_data = response.json()

        assert "access_token" in json_data
        assert "refresh_token" in json_data

        assert 'access_token' in response.cookies
        assert 'refresh_token' in response.cookies

        me_response = await client.get('/users/me')
        assert me_response.status_code == 200

        logout_response = await client.post('/auth/logout')
        assert logout_response.status_code == 200

        me_response = await client.get('/users/me')
        assert me_response.status_code == 401

        await client.post("/auth/login", json=valid_data)
        me_response = await client.get('/users/me')
        resp_data = me_response.json()
        user_id = resp_data.get('id')

        assert user_id is not None

        delete_response = await client.delete(f'/users/delete/{user_id}')
        assert delete_response.status_code == 204

        response = await client.post('/auth/register', json=valid_data)
        assert response.status_code == 201
