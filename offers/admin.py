from django.contrib import admin
from .models import Offre


@admin.action(description="Suspendre les offres sélectionnées")
def suspendre(modeladmin, request, queryset):
    queryset.update(statut=Offre.Statut.SUSPENDUE)


@admin.action(description="Publier les offres sélectionnées")
def publier(modeladmin, request, queryset):
    queryset.update(statut=Offre.Statut.PUBLIEE)


@admin.register(Offre)
class OffreAdmin(admin.ModelAdmin):
    list_display = ('titre', 'entreprise', 'type', 'localisation', 'date_limite', 'statut')
    list_filter = ('type', 'statut', 'localisation')
    search_fields = ('titre', 'description')
    actions = [suspendre, publier]