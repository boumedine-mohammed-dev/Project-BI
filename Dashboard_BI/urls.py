"""
URL configuration for Dashboard_BI project.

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
from django.contrib import admin
from django.urls import path,include
from Project_BI.views import login_view, refresh_view, logout_view, register_view, me_view, update_profile_image, admin_users_view, admin_approve_user
urlpatterns = [
    path('admin/', admin.site.urls),
    path('',include("Project_BI.urls")),
    path('api/register/', register_view),
    path('api/login/', login_view),
    path('api/refresh/', refresh_view),
    path('api/logout/', logout_view),
    path('api/me/', me_view),
    path('api/upload-image/', update_profile_image),
    path('api/admin/users/', admin_users_view),
    path('api/admin/users/<int:user_id>/approve/', admin_approve_user),
]
