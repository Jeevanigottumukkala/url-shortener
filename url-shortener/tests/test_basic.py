import pytest
from app.main import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_check(client):
    response = client.get('/')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'
    assert data['service'] == 'URL Shortener API'

def test_shorten_url_success(client):
    long_url = 'https://www.example.com/very/long/url'
    response = client.post('/api/shorten', json={'url': long_url})
    assert response.status_code == 200
    data = response.get_json()
    assert 'short_code' in data
    assert 'short_url' in data

def test_shorten_url_invalid(client):
    response = client.post('/api/shorten', json={'url': 'not-a-url'})
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data

def test_redirect_and_stats(client):
    long_url = 'https://www.example.com/abc'
    # Shorten URL
    resp = client.post('/api/shorten', json={'url': long_url})
    code = resp.get_json()['short_code']
    # Redirect
    redirect_resp = client.get(f'/{code}', follow_redirects=False)
    assert redirect_resp.status_code == 302
    assert redirect_resp.headers['Location'] == long_url
    # Stats
    stats_resp = client.get(f'/api/stats/{code}')
    stats = stats_resp.get_json()
    assert stats['url'] == long_url
    assert stats['clicks'] == 1
    assert 'created_at' in stats

def test_redirect_404(client):
    response = client.get('/notfound', follow_redirects=False)
    assert response.status_code == 404

def test_stats_404(client):
    response = client.get('/api/stats/notfound')
    assert response.status_code == 404
    data = response.get_json()
    assert 'error' in data