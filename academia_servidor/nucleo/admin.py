from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

# Importe TODOS os seus modelos
from .models import Usuario, Aluno, Professor, Notas, Material, Pagamentos

#
# Esta é a configuração para o Usuário customizado.
# Ela diz ao Django para mostrar o campo 'role'.
#
class CustomUserAdmin(UserAdmin):
    # Copia os 'fieldsets' (seções) padrões do UserAdmin
    # e adiciona uma nova seção chamada "Papel Customizado"
    fieldsets = UserAdmin.fieldsets + (
        ('Papel Customizado', {'fields': ('role',)}),
    )

# Registra o Usuário com a configuração customizada
admin.site.register(Usuario, CustomUserAdmin)

# Registra os outros modelos normalmente
admin.site.register(Aluno)
admin.site.register(Professor)
admin.site.register(Notas)
admin.site.register(Material)
admin.site.register(Pagamentos)