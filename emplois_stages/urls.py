from django.contrib import admin
from django.urls import path, include
from offers.views import AccueilView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', AccueilView.as_view(), name='accueil'),
    path('', include('accounts.urls')),
    path('offres/', include('offers.urls')),
    path('candidatures/', include('applications.urls')),
]

