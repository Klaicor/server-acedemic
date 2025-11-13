# Em: nucleo/urls.py

from django.urls import path, include
from . import views
from rest_framework.authtoken.views import obtain_auth_token 
from rest_framework.routers import DefaultRouter 

router = DefaultRouter()
# Registra o ViewSet de Alunos do Admin
# A URL base será /api/admin/alunos/
router.register(r'api/admin/alunos', views.AdminAlunoViewSet, basename='admin-aluno')


urlpatterns = [
    # Url utilizada para liberar o acesso para os alunos
    path('api/minhas-notas/', views.MinhasNotasView.as_view(), name='minhas-notas'),
    path('api/login/', obtain_auth_token, name='api-login'),

    # Url utilizada para o professor
    path('api/professor/lancar-nota/',views.ProfessorNotasView.as_view(), name='prof-lancar-nota'),

    # URL para o Professor fazer o upload (POST)
    path('api/professor/upload-material/', views.ProfessorMaterialView.as_view(), name='prof-upload-material'),

    # URL para o Aluno ver os materiais (GET)
    path('api/aluno/materiais/', views.AlunoMaterialView.as_view(), name='aluno-ver-materiais'),

    # URL para o Admin lançar pagamentos (POST)
    path('api/admin/lancar-pagamento/', views.AdminPagamentoView.as_view(), name='admin-lancar-pagamento'),

    # URL para o Aluno ver seus pagamentos (GET)
    path('api/aluno/meus-pagamentos/', views.AlunoPagamentoView.as_view(), name='aluno-ver-pagamentos'),


    # NOVA URL PARA O PERFIL DO ALUNO (GET e PATCH)
    path('api/aluno/meu-perfil/', views.AlunoProfileView.as_view(), name='aluno-meu-perfil'),

    # NOVA URL PARA O PROFESSOR VER A LISTA DE ALUNOS
    path('api/professor/listar-alunos/', views.ProfessorListaAlunosView.as_view(), name='prof-listar-alunos'),

    # URL do ROUTER
    path('', include(router.urls)),
]