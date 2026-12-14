from django.urls import path
from crypto import views

urlpatterns = [
    path('', views.homepage, name='homepage')
]

from django.contrib import admin
from django.urls import path, include
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('crypto.urls')),
]