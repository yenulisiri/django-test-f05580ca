import json
from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculate')
        self.calculations_url = reverse('calculations')

    def test_addition_successful(self):
        data = {'operation': 'add', 'num1': 2.5, 'num2': 3.7}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 6.2)

    def test_addition_mixed_signs(self):
        data = {'operation': 'add', 'num1': 5.0, 'num2': -2.5}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 2.5)

    def test_addition_invalid_operand(self):
        data = {'operation': 'add', 'num1': 'abc', 'num2': 1.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Invalid number format.')

    def test_addition_missing_operand(self):
        data = {'operation': 'add', 'num1': 2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Missing parameters.')

    def test_subtraction_successful(self):
        data = {'operation': 'subtract', 'num1': 10.5, 'num2': 5.2}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.3)

    def test_subtraction_negative_from_positive(self):
        data = {'operation': 'subtract', 'num1': 7.0, 'num2': -3.5}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 10.5)

    def test_subtraction_invalid_input(self):
        data = {'operation': 'subtract', 'num1': 'abc', 'num2': 5.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Invalid number format.')

    def test_subtraction_missing_input(self):
        data = {'operation': 'subtract', 'num1': 10.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Missing parameters.')

    def test_multiplication_successful(self):
        data = {'operation': 'multiply', 'num1': 2.5, 'num2': 4.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 10.0)

    def test_multiplication_positive_negative(self):
        data = {'operation': 'multiply', 'num1': 3.2, 'num2': -2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -6.4)

    def test_multiplication_invalid_input(self):
        data = {'operation': 'multiply', 'num1': 'abc', 'num2': 2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Invalid number format.')

    def test_multiplication_missing_input(self):
        data = {'operation': 'multiply', 'num1': 2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Missing parameters.')

    def test_division_successful(self):
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

    def test_division_negative_positive(self):
        data = {'operation': 'divide', 'num1': -15.0, 'num2': 3.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -5.0)

    def test_division_by_zero(self):
        data = {'operation': 'divide', 'num1': 5.0, 'num2': 0.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Division by zero is not allowed.')

    def test_division_invalid_input(self):
        data = {'operation': 'divide', 'num1': 'abc', 'num2': 5.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(response.data['error'], 'Invalid number format.')

    def test_get_calculations(self):
        Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        response = self.client.get(self.calculations_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['num1'], 10.0)

    def test_get_calculation_detail(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation_detail', args=[calculation.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 10.0)

    def test_get_calculation_detail_not_found(self):
        url = reverse('calculation_detail', args=[999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_put_calculation_detail(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation_detail', args=[calculation.pk])
        data = {'num1': 20.0, 'num2': 10.0, 'operation': 'subtract', 'result': 10.0}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 20.0)
        calculation.refresh_from_db()
        self.assertEqual(calculation.num1, 20.0)

    def test_delete_calculation_detail(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation_detail', args=[calculation.pk])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)