from django.contrib import admin
from django.urls import path, include
from django.http import HttpResponse


def home(request):
    return HttpResponse("SmartCart AI Backend Running 🚀")


urlpatterns = [
    path('', home),                 # Home page
    path('admin/', admin.site.urls), # Django admin
    path('api/', include('store.urls')), # All API routes
]