from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied


class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Classe de base : n'autorise que les utilisateurs ayant le bon rôle.
    Les classes filles (héritage) définissent simplement `role_requis`."""
    role_requis = None

    def test_func(self):
        return self.request.user.role == self.role_requis

    def handle_no_permission(self):
        # Non connecté -> page de connexion ; connecté mais mauvais rôle -> erreur 403
        if self.request.user.is_authenticated:
            raise PermissionDenied
        return super().handle_no_permission()


class EtudiantRequiredMixin(RoleRequiredMixin):
    role_requis = 'etudiant'


class EntrepriseRequiredMixin(RoleRequiredMixin):
    role_requis = 'entreprise'


class AdminRequiredMixin(RoleRequiredMixin):
    role_requis = 'admin'