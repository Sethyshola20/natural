"""
URL configuration for mysite project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from api import views as api_views
from . import views as mysite_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    
    # UI Components
    path('components/navbar/', api_views.navbar, name='navbar'),
    path('components/hero/', api_views.hero, name='hero'),
    path('components/features/', api_views.features, name='features'),
    path('components/footer/', api_views.footer, name='footer'),
    path('components/login_form/', api_views.login_form, name='login_form_comp'),
    path('components/register_form/', api_views.register_form, name='register_form_comp'),
    
    # Auth UI fragments (matching user link changes)
    path('auth/login_form/', api_views.login_form, name='login_form_auth'),
    path('auth/register_form/', api_views.register_form, name='register_form_auth'),

    # File-Based Routing (Pages)
    path('', mysite_views.pages_view, name='index'),
    path('<path:route>/', mysite_views.pages_view, name='pages'),
]
