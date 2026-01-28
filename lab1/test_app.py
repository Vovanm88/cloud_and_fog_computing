import pytest
import redis
from unittest.mock import patch
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture
def mock_redis():
    with patch('app.cache') as mock_cache:
        mock_cache.incr.return_value = 1
        mock_cache.ping.return_value = True
        yield mock_cache

def test_hello_endpoint(client, mock_redis):
    response = client.get('/')
    assert response.status_code == 200
    assert b'Интернет-магазин' in response.data
    assert b'Количество посещений: 1' in response.data
    mock_redis.incr.assert_called_once_with('hits')

def test_hello_endpoint_increments_counter(client, mock_redis):
    mock_redis.incr.return_value = 5
    response = client.get('/')
    assert response.status_code == 200
    assert b'Количество посещений: 5' in response.data

def test_health_endpoint_success(client, mock_redis):
    response = client.get('/health')
    assert response.status_code == 200
    assert response.data == b'OK'
    mock_redis.ping.assert_called_once()

def test_health_endpoint_failure(client):
    with patch('app.cache') as mock_cache:
        mock_cache.ping.side_effect = redis.ConnectionError("Connection failed")
        response = client.get('/health')
        assert response.status_code == 500
        assert b'Redis connection failed' in response.data
