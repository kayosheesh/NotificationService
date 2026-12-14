
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(monkeypatch):
    async def mock_publish(notification_id: str):
        pass

    # Не отправляем тестовые уведомления в реальную очередь.
    monkeypatch.setattr(
        "app.routes.notifications.publish_notification",
        mock_publish
    )

    with TestClient(app) as test_client:
        yield test_client


def test_create_notification(client):
    response = client.post(
        "/notifications/",
        json={
            "recipient": "1247197420",
            "message": "Тестовое уведомление"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["recipient"] == "1247197420"
    assert data["message"] == "Тестовое уведомление"
    assert data["status"] == "pending"
    assert "id" in data


def test_get_existing_notification(client):
    create_response = client.post(
        "/notifications/",
        json={
            "recipient": "1247197420",
            "message": "Проверка получения уведомления"
        }
    )

    notification_id = create_response.json()["id"]

    response = client.get(
        f"/notifications/{notification_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == notification_id


def test_get_nonexistent_notification(client):
    response = client.get(
        "/notifications/000000000000000000000000"
    )

    assert response.status_code == 404


def test_create_notification_without_message(client):
    response = client.post(
        "/notifications/",
        json={
            "recipient": "1247197420"
        }
    )

    assert response.status_code == 422
