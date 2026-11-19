from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User, Etudiant, Entreprise


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    # On ajoute nos champs à l'écran standard de Django
    fieldsets = UserAdmin.fieldsets + (('Infos plateforme', {'fields': ('role', 'telephone')}),)
    add_fieldsets = UserAdmin.add_fieldsets + (('Infos plateforme', {'fields': ('role', 'telephone')}),)
    list_display = ('username', 'email', 'role', 'is_active')
    list_filter = ('role', 'is_active')


@admin.register(Etudiant)
class EtudiantAdmin(admin.ModelAdmin):
    list_display = ('user', 'formation')
    search_fields = ('user__username', 'formation')


@admin.register(Entreprise)
class EntrepriseAdmin(admin.ModelAdmin):
    list_display = ('nom', 'secteur', 'user')
    search_fields = ('nom', 'secteur')