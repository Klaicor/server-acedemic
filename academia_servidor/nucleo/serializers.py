from rest_framework import serializers
from .models import Notas ,Material , Pagamentos ,Aluno ,Usuario

class NotasSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notas

        ## O professor vai precisar enviar o 'aluno' (o ID dele) ao criar uma nota.
        fields = ['id', 'aluno', 'nota_valor', 'relatorio_desc', 'data']
        
        # ATUALIZAÇÃO: Marcamos 'data' como 'read_only' (somente leitura),
        # pois ela é preenchida automaticamente pelo servidor.
        read_only_fields = ['data']

##SERIALIZADOR DE MATERIAL
#
class MaterialSerializer(serializers.ModelSerializer):
    # Para mostrar o nome do professor em vez do ID (Bônus!)
    professor = serializers.StringRelatedField()

    class Meta:
        model = Material
        # Define os campos que o Aluno irá ver (GET)
        fields = ['id', 'titulo', 'texto', 'data_upload', 'professor']

        # O professor não precisa enviar 'data_upload' ou 'professor' no POST
        # Nós preenchemos isso automaticamente no 'views.py'
        read_only_fields = ['data_upload', 'professor']

## SERIALIZADOR DE PAGAMENTO
#
class PagamentoSerializer(serializers.ModelSerializer):
    # Para mostrar o nome do aluno em vez do ID 
    aluno = serializers.StringRelatedField()

    class Meta:
        model = Pagamentos
        # Define os campos que o Aluno irá ver (GET)
        fields = ['id', 'aluno', 'valor', 'status', 'data_vencimento']
        read_only_fields = ['status', 'aluno'] # Status e Aluno são definidos no backend

# Serializador para o Admin criar um pagamento
class AdminPagamentoCreateSerializer(serializers.ModelSerializer):
     class Meta:
        model = Pagamentos
        # O Admin só precisa enviar estes campos:
        fields = ['aluno', 'valor', 'data_vencimento']

    # Serializador para mostrar as informações do Usuário (somente leitura)
class UserInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ['id', 'first_name', 'last_name', 'email']

#
#  SERIALIZER PARA O CASO DE USO "MANTER ALUNO"
#
class AlunoSerializer(serializers.ModelSerializer):
    # Mostra os dados do usuário aninhado (somente leitura)
    usuario = UserInfoSerializer(read_only=True) 

    class Meta:
        model = Aluno

        # Campos que o Admin pode ver e editar
        # (Puxado do seu 'models.py' que você me enviou)
        fields = [
            'usuario', 
            'matricula', 
            'curso', 
            'notaNP1', 
            'notaNP2', 
            'notaPIM'
        ]


# 3. SERIALIZER PARA O ALUNO "MANTER ALUNO" (VER/EDITAR O PRÓPRIO PERFIL)
#

# Este serializador é para ATUALIZAR os dados do Usuário (nome, etc.)
class UserProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ['first_name', 'last_name'] # Campos que o aluno PODE mudar

class AlunoProfileSerializer(serializers.ModelSerializer):
    # Usamos o serializador acima para mostrar os dados do usuário
    # e permitir que ele seja atualizado de forma aninhada
    usuario = UserProfileUpdateSerializer()

    class Meta:
        model = Aluno
        # Campos que o aluno pode VER
        fields = [
            'usuario', 
            'matricula', 
            'curso', 
            'notaNP1', 
            'notaNP2', 
            'notaPIM'
        ]
        # Campos que o aluno NÃO PODE mudar
        read_only_fields = ['matricula', 'notaNP1', 'notaNP2', 'notaPIM']

    # Esta função  lida com a atualização aninhada
    def update(self, instance, validated_data):
        # 1. Pega os dados do usuário (ex: "first_name") se eles existirem
        user_data = validated_data.pop('usuario', {})

        # 2. Atualiza os campos do Aluno (ex: "curso")
        instance.curso = validated_data.get('curso', instance.curso)
        instance.save()

        # 3. Atualiza os campos do Usuário (ex: "first_name")
        user = instance.usuario
        user.first_name = user_data.get('first_name', user.first_name)
        user.last_name = user_data.get('last_name', user.last_name)
        user.save()

        return instance