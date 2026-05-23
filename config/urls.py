"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.urls import include, path
from django.views.generic import RedirectView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

API_PREFIX = 'proyecto-final10'

urlpatterns = [
    path(f'{API_PREFIX}/', RedirectView.as_view(url=f'/{API_PREFIX}/api/', permanent=False), name='index'),
    # URLs actuales del proyecto.
    path(f'{API_PREFIX}/api/auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path(f'{API_PREFIX}/api/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path(f'{API_PREFIX}/api/', include('core.urls')),
]
