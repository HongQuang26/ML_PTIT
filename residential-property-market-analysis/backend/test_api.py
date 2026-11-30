import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from api import app

class ApiTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
    def test_markets_and_predictions(self):
        self.assertEqual(self.client.get('/api/health').json()['status'], 'ok')
        for market in ('ames', 'king_county'):
            r = self.client.get(f'/api/markets/{market}')
            self.assertEqual(r.status_code, 200)
            m = r.json()['metrics']
            request = {'market':market,'living_area':1800,'lot_area':8000,'bedrooms':3,'bathrooms':2,'year_built':1970,'sale_year':m['year_max'],'location':m['locations'][0]}
            result = self.client.post('/api/predict', json=request)
            self.assertEqual(result.status_code, 200, result.text)
            body = result.json()
            self.assertLessEqual(body['lower'], body['prediction'])
            self.assertGreaterEqual(body['upper'], body['prediction'])
            request['location'] = 'not-a-location'
            self.assertEqual(self.client.post('/api/predict', json=request).status_code, 422)
            request['location'] = m['locations'][0]; request['year_built'] = 2015; request['sale_year'] = 2006
            self.assertEqual(self.client.post('/api/predict', json=request).status_code, 422)
    def test_nonfinite_predictions_return_error(self):
        m = self.client.get('/api/markets/ames').json()['metrics']
        request = {'market':'ames','living_area':1800,'lot_area':8000,'bedrooms':3,'bathrooms':2,'year_built':1970,'sale_year':m['year_max'],'location':m['locations'][0]}
        for invalid in (float('nan'), float('inf'), float('-inf')):
            with self.subTest(invalid=invalid), patch('api.read_model') as model:
                model.return_value.predict.return_value = [invalid]
                self.assertEqual(self.client.post('/api/predict', json=request).status_code, 500)

    def test_removed_international_market(self):
        self.assertEqual(self.client.get('/api/vietnam').status_code, 404)
        self.assertEqual(self.client.post('/api/vietnam/predict', json={}).status_code, 404)
        self.assertEqual(self.client.get('/api/markets/vietnam').status_code, 422)

    def test_input_bounds(self):
        r = self.client.post('/api/predict', json={'market':'ames','living_area':-1,'lot_area':8000,'bedrooms':3,'bathrooms':2,'year_built':1970,'sale_year':2010,'location':'anything'})
        self.assertEqual(r.status_code, 422)

if __name__ == '__main__':
    unittest.main()
