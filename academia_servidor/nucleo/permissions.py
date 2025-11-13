from rest_framework import permissions

class IsAdminRole(permissions.BasePermission):
    """
    Permissão customizada para permitir acesso apenas a usuários
    com o papel (role) de 'admin'.
    """
    message = 'Acesso negado. Apenas Administradores podem executar esta ação.'

    def has_permission(self, request, view):
        # O usuário deve estar logado E ter o papel (role) 'admin'
        return request.user and request.user.is_authenticated and request.user.role == 'admin'
    

class IsProfessorRole(permissions.BasePermission):
    """
    Permissão customizada para permitir acesso apenas a usuários
    com o papel (role) de 'professor'.
    """
    message = 'Acesso negado. Apenas Professores podem executar esta ação.'

    def has_permission(self, request, view):
        # O usuário deve estar logado E ter o papel (role) 'professor'
        return request.user and request.user.is_authenticated and request.user.role == 'professor'