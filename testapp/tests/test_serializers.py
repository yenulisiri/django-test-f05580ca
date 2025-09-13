from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculation_data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': 'add',
            'result': 15.0
        }
        self.calculation = Calculation.objects.create(
            num1=10.0,
            num2=5.0,
            operation='add',
            result=15.0
        )

    def test_serializer_valid_data(self):
        serializer = CalculationSerializer(data=self.calculation_data)
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        self.assertEqual(validated_data['num1'], 10.0)
        self.assertEqual(validated_data['num2'], 5.0)
        self.assertEqual(validated_data['operation'], 'add')
        self.assertEqual(validated_data['result'], 15.0)

    def test_serializer_invalid_data(self):
        invalid_data = {
            'num1': 'abc',
            'num2': 5.0,
            'operation': 'add',
            'result': 15.0
        }
        serializer = CalculationSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('num1', serializer.errors)

    def test_serializer_create(self):
        serializer = CalculationSerializer(data=self.calculation_data)
        serializer.is_valid(raise_exception=True)
        calculation = serializer.save()
        self.assertEqual(calculation.num1, 10.0)
        self.assertEqual(calculation.num2, 5.0)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 15.0)

    def test_serializer_update(self):
        serializer = CalculationSerializer(self.calculation, data={'operation': 'subtract'}, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        self.calculation.refresh_from_db()
        self.assertEqual(self.calculation.operation, 'subtract')