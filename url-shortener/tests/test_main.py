import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.main import app

import pytest

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client
    app.store.clear()

def test_health_check(client):
    res = client.get('/')
    assert res.status_code == 200
    assert res.get_json()['status'] == "healthy"

def test_shorten_url(client):
    res = client.post('/api/shorten', json={"url": "https://example.com"})
    data = res.get_json()
    assert res.status_code == 201
    assert "short_code" in data
    assert "short_url" in data

def test_redirect(client):
    res = client.post('/api/shorten', json={"url": "https://example.com"})
    short_code = res.get_json()['short_code']
    redir = client.get(f'/{short_code}', follow_redirects=False)
    assert redir.status_code == 302
    assert redir.headers['Location'] == "https://example.com"

def test_stats(client):
    res = client.post('/api/shorten', json={"url": "https://example.com"})
    short_code = res.get_json()['short_code']
    client.get(f'/{short_code}')  # simulate click
    stats = client.get(f'/api/stats/{short_code}')
    data = stats.get_json()
    assert stats.status_code == 200
    assert data['clicks'] == 1
    assert data['url'] == "https://example.com"

def test_invalid_url(client):
    res = client.post('/api/shorten', json={"url": "invalid-url"})
    assert res.status_code == 400
