import unittest
from flask import Flask
from shortener.routes import app as shortener_app

class TestURLShortener(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = shortener_app
        cls.client = cls.app.test_client()
        cls.app.config['TESTING'] = True

    def test_shorten_url(self):
        response = self.client.post('/api/shorten', json={'url': 'https://www.example.com/very/long/url'})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('short_code', data)
        self.assertEqual(len(data['short_code']), 6)

    def test_redirect_url(self):
        # First, shorten a URL to get a short code
        response = self.client.post('/api/shorten', json={'url': 'https://www.example.com/redirect/test'})
        short_code = response.get_json()['short_code']

        # Now, test the redirection
        response = self.client.get(f'/{short_code}')
        self.assertEqual(response.status_code, 302)  # Check for redirection
        self.assertEqual(response.headers['Location'], 'https://www.example.com/redirect/test')

    def test_redirect_nonexistent_code(self):
        response = self.client.get('/nonexistent')
        self.assertEqual(response.status_code, 404)

    def test_analytics(self):
        # Shorten a URL to get a short code
        response = self.client.post('/api/shorten', json={'url': 'https://www.example.com/analytics/test'})
        short_code = response.get_json()['short_code']

        # Redirect to increment click count
        self.client.get(f'/{short_code}')

        # Now, check the analytics
        response = self.client.get(f'/api/stats/{short_code}')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['url'], 'https://www.example.com/analytics/test')
        self.assertEqual(data['clicks'], 1)

    def test_analytics_nonexistent_code(self):
        response = self.client.get('/api/stats/nonexistent')
        self.assertEqual(response.status_code, 404)

if __name__ == '__main__':
    unittest.main()