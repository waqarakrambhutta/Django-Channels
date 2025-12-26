from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("chat/", include("chat.urls")),
    path('admin/', admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path('api-auth/', include('rest_framework.urls')),
]
