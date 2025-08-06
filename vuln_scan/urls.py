from django.contrib import admin
from django.urls import path, include
from scan.views import scan

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', scan, name='home'),  # Changed from path('scan/', include('scan.urls'))
]