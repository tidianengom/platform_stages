from django.urls import path
from . import views

urlpatterns = [
    path('postuler/<int:pk>/', views.PostulerView.as_view(), name='postuler'),
    path('mes-candidatures/', views.MesCandidaturesView.as_view(), name='mes_candidatures'),
    path('recues/', views.CandidaturesRecuesView.as_view(), name='candidatures_recues'),
    path('<int:pk>/statut/', views.ChangerStatutView.as_view(), name='changer_statut'),
]