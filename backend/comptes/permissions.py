"""
Permissions basées sur le rôle de l'utilisateur.

Principe :
  - Un superutilisateur ou un utilisateur DIRECTION a tous les droits.
  - Pour les autres rôles, on définit qui peut LIRE et qui peut ÉCRIRE,
    ressource par ressource, via la fabrique `role_permission(...)`.
"""
from rest_framework.permissions import BasePermission, SAFE_METHODS

from .models import Utilisateur


def role_permission(lecture=None, ecriture=None):
    """
    Construit une classe de permission.
      - lecture : ensemble de rôles autorisés à lire (None = tous les connectés)
      - ecriture : ensemble de rôles autorisés à écrire (None = tous les connectés)
    DIRECTION et superutilisateur passent toujours.
    """

    class _RolePermission(BasePermission):
        roles_lecture = lecture
        roles_ecriture = ecriture

        def has_permission(self, request, view):
            user = request.user
            if not user or not user.is_authenticated:
                return False
            if user.is_superuser or user.role == Utilisateur.Role.DIRECTION:
                return True
            roles = self.roles_lecture if request.method in SAFE_METHODS else self.roles_ecriture
            if roles is None:
                return True
            return user.role in roles

    return _RolePermission


# Raccourcis de rôles
DIRECTION = Utilisateur.Role.DIRECTION
SECRETARIAT = Utilisateur.Role.SECRETARIAT
ENSEIGNANT = Utilisateur.Role.ENSEIGNANT
COMPTABLE = Utilisateur.Role.COMPTABLE
