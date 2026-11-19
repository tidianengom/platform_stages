from django.urls import path
from . import views

urlpatterns = [
    path('', views.OffreListView.as_view(), name='offre_list'),
    path('mes-offres/', views.MesOffresView.as_view(), name='mes_offres'),
    path('nouvelle/', views.OffreCreateView.as_view(), name='offre_create'),
    path('<int:pk>/', views.OffreDetailView.as_view(), name='offre_detail'),
    path('<int:pk>/modifier/', views.OffreUpdateView.as_view(), name='offre_update'),
    path('<int:pk>/cloturer/', views.OffreCloturerView.as_view(), name='offre_cloturer'),
]