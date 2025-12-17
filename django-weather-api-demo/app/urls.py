from django.urls import path
from .views import WeatherViewSet, home

weather_list = WeatherViewSet.as_view({
    "get": "list",
    "post": "create"
})
weather_detail = WeatherViewSet.as_view({
    "get": "retrieve"
})

urlpatterns = [
    # REST API
    path("weather/", weather_list),
    path("weather/<int:pk>/", weather_detail),

    # Dashboard home
    path("", home, name="home"),
]
