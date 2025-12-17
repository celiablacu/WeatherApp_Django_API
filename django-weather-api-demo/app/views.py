from rest_framework import viewsets, status
from rest_framework.response import Response
from django.shortcuts import render, redirect, get_object_or_404

from .models import Weather
from .serializers import WeatherSerializer
from .services import fetch_weather_from_api

# --------------------------
# REST API ViewSet
# --------------------------
class WeatherViewSet(viewsets.ViewSet):

    def list(self, request):
        queryset = Weather.objects.all().order_by("-created_at")
        serializer = WeatherSerializer(queryset, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        weather = get_object_or_404(Weather, pk=pk)
        serializer = WeatherSerializer(weather)
        return Response(serializer.data)

    def create(self, request):
        city = request.data.get("city")
        if not city:
            return Response({"error": "City is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            api_data = fetch_weather_from_api(city)
        except Exception as e:
            return Response({"error": "External API failed", "details": str(e)}, status=status.HTTP_502_BAD_GATEWAY)

        weather = Weather.objects.create(
            city=city,
            temperature=api_data["main"]["temp"],
            humidity=api_data["main"]["humidity"],
            description=api_data["weather"][0]["description"],
            icon_code=api_data["weather"][0]["icon"]
        )
        serializer = WeatherSerializer(weather)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

# --------------------------
# Home Dashboard View
# --------------------------
def home(request):
    """
    Home page: list cities, add new city, delete city with icons
    """
    error = None

    # Add city
    if request.method == "POST" and "add_city" in request.POST:
        city_name = request.POST.get("city")
        if city_name:
            try:
                api_data = fetch_weather_from_api(city_name)
                Weather.objects.create(
                    city=city_name,
                    temperature=api_data["main"]["temp"],
                    humidity=api_data["main"]["humidity"],
                    description=api_data["weather"][0]["description"],
                    icon_code=api_data["weather"][0]["icon"]
                )
            except Exception as e:
                error = f"Failed to add city: {e}"

    # Delete city
    if request.method == "POST" and "delete_city" in request.POST:
        city_id = request.POST.get("city_id")
        try:
            city = get_object_or_404(Weather, pk=city_id)
            city.delete()
        except Exception as e:
            error = f"Failed to delete city: {e}"

    cities = Weather.objects.all().order_by("-created_at")

    # Add icon_url for template
    for city in cities:
        if city.icon_code:
            city.icon_url = f"http://openweathermap.org/img/wn/{city.icon_code}@2x.png"
        else:
            city.icon_url = None

    return render(request, "home.html", {"cities": cities, "error": error})
