from django.urls import path
from crypto import views

urlpatterns = [
    path('', views.homepage, name='homepage')
]