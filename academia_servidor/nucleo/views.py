
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import TokenAuthentication

from .models import Aluno, Notas, Material ,Professor
from .serializers import NotasSerializer ,MaterialSerializer ,PagamentoSerializer ,AdminPagamentoCreateSerializer , AlunoSerializer, AlunoProfileSerializer
from rest_framework import viewsets, status, generics
from .permissions import IsAdminRole , IsProfessorRole


#
# Este é o endpoint para o Caso de Uso: "Aluno: Consultar notas"
#
class MinhasNotasView(APIView):
    # 1. CORREÇÃO: Deve ser 'authentication_classes' (plural)
    authentication_classes = [TokenAuthentication]
    
    # 2. CORREÇÃO: Deve ser 'permission_classes' (plural)
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Este método GET é o "Fluxo principal 5: Pode pedir a emissão de notas" [user request]
        """
        
        # 3. Verifica se o usuário logado tem o papel de 'aluno'
        #    (A grafia 'role' aqui está correta)
        if request.user.role != 'aluno':
            return Response(
                {"erro": "Acesso negado. Apenas alunos podem ver notas."}, 
                status=403 # HTTP 403 Forbidden
            )
        
        try:
            # 4. Encontra o perfil 'Aluno' ligado ao 'Usuario' logado
            aluno_logado = request.user.aluno 
            
            # 5. Busca todas as notas associadas a esse aluno
            notas = aluno_logado.notas.all()
            
            # 6. Converte as notas para JSON usando o Serializador
            serializer = NotasSerializer(notas, many=True)
            
            # 7. Retorna o JSON com as notas
            return Response(serializer.data)
            
        except Aluno.DoesNotExist:
            return Response(
                {"erro": "Perfil de aluno não encontrado para este usuário."}, 
                status=404 # HTTP 404 Not Found
            )
        
#Este é o endponit para o Caso de Uso : "Notas" : professor" [user_request]

class ProfessorNotasView(APIView):
    #Usamos a mesma autentificação de antes
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        Este método POST permite ao professor criar (lançar) uma nova nota.
        """
        # Verifica se o usario logado é um professor
        if request.user.role != 'professor':
            return Response(
                {"erro": "Acesso negado. Apenas professores podem lançar notas."},
                status=403 # HTTP 403 Forbidden
            )
        # Pega os dados que o professor enviou no 'corpo' da requisição
        serializer = NotasSerializer(data=request.data)

        # Valida se os dados estão corretos 
        if serializer.is_valid():
            # Realiza o salvamento no banco de dados do django
            serializer.save()
            # Retorna o JSON da nota que acabou de ser criado
            return Response(serializer.data, status=201) # Created
        # Se os dados forem inválidos, retorna os erros
        return Response(serializer.errors, status=400)# Error request
    
## VIEW PARA O PROFESSOR FAZER UPLOAD DE MATERIAL
#
class ProfessorMaterialView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        Este método POST permite ao professor criar (upload) um novo material.
        """
        if request.user.role != 'professor':
            return Response(
                {"erro": "Acesso negado. Apenas professores podem fazer upload de materiais."},
                status=403
            )

        serializer = MaterialSerializer(data=request.data)

        if serializer.is_valid():
            # Vincula o material ao professor que está logado ANTES de salvar
            serializer.save(professor=request.user.professor)
            return Response(serializer.data, status=201) # 201 Created

        return Response(serializer.errors, status=400) # 400 Bad Request

#
#  VIEW PARA O ALUNO ACESSAR O MATERIAL
#
class AlunoMaterialView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Este método GET permite ao aluno listar todos os materiais de estudo.
        """
        if request.user.role != 'aluno':
            return Response(
                {"erro": "Acesso negado. Apenas alunos podem ver materiais."},
                status=403
            )

        # Por enquanto, retorna TODOS os materiais.
        # (Poderíamos filtrar por curso no futuro)
        todos_materiais = Material.objects.all().order_by('-data_upload')

        serializer = MaterialSerializer(todos_materiais, many=True)
        return Response(serializer.data)
    

## VIEW PARA O ADMIN LANÇAR PAGAMENTOS
#
class AdminPagamentoView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        Este método POST permite ao Admin (+LançarBoletos)
        """
        # Usamos 'admin' para o papel (role)
        if request.user.role != 'admin':
            return Response(
                {"erro": "Acesso negado. Apenas Administradores podem lançar pagamentos."},
                status=403
            )

        serializer = AdminPagamentoCreateSerializer(data=request.data)

        if serializer.is_valid():
            # Vincula o pagamento ao admin que está logado
            serializer.save(lancado_por=request.user)
            return Response(serializer.data, status=201)

        return Response(serializer.errors, status=400)

#
# 3. VIEW PARA O ALUNO ACESSAR SEUS PAGAMENTOS
#
class AlunoPagamentoView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Este método GET permite ao aluno listar seus pagamentos pendentes.
        """
        if request.user.role != 'aluno':
            return Response(
                {"erro": "Acesso negado. Apenas alunos podem ver seus pagamentos."},
                status=403
            )

        try:
            # Busca todos os pagamentos ligados ao aluno logado
            pagamentos_do_aluno = request.user.aluno.pagamentos.all().order_by('data_vencimento')

            # Serializa usando o PagamentoSerializer (que é 'read-only')
            serializer = PagamentoSerializer(pagamentos_do_aluno, many=True)
            return Response(serializer.data)
        except Aluno.DoesNotExist:
            return Response({"erro": "Perfil de aluno não encontrado."}, status=404)
        
##VIEW PARA O ADMIN MANTER ALUNOS (CRUD)
#
class AdminAlunoViewSet(viewsets.ModelViewSet):
    """
    API que permite ao Admin:
    - Listar (GET) todos os alunos
    - Ver (GET) um aluno específico
    - Modificar (PUT/PATCH) um aluno
    - Deletar (DELETE) um aluno

    """
    queryset = Aluno.objects.all().order_by('usuario__first_name')
    serializer_class = AlunoSerializer

    # Define a autenticação e as permissões
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated, IsAdminRole] # Usa a permissão customizada

    #
    # Desabilitar a criação (POST) por esta view
    # "Cadastrar novo aluno" é um caso de uso separado
    #
    def create(self, request, *args, **kwargs):
        return Response(
            {"erro": "Esta API é apenas para manter (ver, alterar, deletar). Use a API de cadastro."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )

#
# VIEW PARA O ALUNO VER E EDITAR O PRÓPRIO PERFIL
#
class AlunoProfileView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Este método GET permite ao aluno "Consultar" seus próprios dados.
        """
        # 1. Verifica se é um aluno
        if request.user.role != 'aluno':
            return Response(
                {"erro": "Acesso negado. Apenas alunos podem ver seu perfil."},
                status=403
            )
        try:
            # 2. Pega o perfil de aluno do usuário logado
            aluno = request.user.aluno
            # 3. Serializa e retorna os dados
            serializer = AlunoProfileSerializer(aluno)
            return Response(serializer.data)
        except Aluno.DoesNotExist:
            return Response({"erro": "Perfil de aluno não encontrado."}, status=404)

    def patch(self, request):
        """
        Este método PATCH permite ao aluno "Alterar" seus próprios dados.
        """
        # 1. Verifica se é um aluno
        if request.user.role != 'aluno':
            return Response(
                {"erro": "Acesso negado. Apenas alunos podem alterar seu perfil."},
                status=403
            )
        try:
            # 2. Pega o perfil de aluno
            aluno = request.user.aluno
            # 3. Atualiza os dados (o 'partial=True' é o que faz ser um PATCH)
            serializer = AlunoProfileSerializer(aluno, data=request.data, partial=True)

            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)

            return Response(serializer.errors, status=400)
        except Aluno.DoesNotExist:
            return Response({"erro": "Perfil de aluno não encontrado."}, status=404)
        
#
#  VIEW PARA O PROFESSOR VER A LISTA DE ALUNOS
#
class ProfessorListaAlunosView(generics.ListAPIView):
    """
    API que permite ao Professor:
    - Listar (GET) todos os alunos

    Usamos 'ListAPIView' porque é uma view genérica
    otimizada apenas para listar (GET) um queryset.
    """
    # O queryset e o serializador são os mesmos que o Admin usa
    queryset = Aluno.objects.all().order_by('usuario__first_name')
    serializer_class = AlunoSerializer

    # Define a autenticação e a permissão específica do Professor
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated, IsProfessorRole]