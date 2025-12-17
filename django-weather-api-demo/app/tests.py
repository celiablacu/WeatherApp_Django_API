from django.test import TestCase
from .models import Weather

class WeatherModelTest(TestCase):

    def test_weather_creation(self):
        weather = Weather.objects.create(
            city="Test",
            temperature=20,
            humidity=50,
            description="clear"
        )
        self.assertEqual(weather.city, "Test")
