from django.db import models
from django.contrib.auth.models import AbstractUser

#
# Aqui estamos criando o 'nucleo.Usuario'
#
class Usuario(AbstractUser):
              #Lista de papéis baseados no Diagram de Caso de Uso)
    ROLE_CHOICES = (
            ('aluno','Aluno'),
            ('professor','Professor'),
            ('admin','Adiministrador'),
            #Pode ser adicionado outros atores futuramente nete trecho
            #('secreataria','Secretaria Academica'),
            #('cordenador','Coordenador'),
    )

    #Este e a parte que define o tipo de usário
    role = models.CharField(max_length=20, choices= ROLE_CHOICES, verbose_name="Papel")

              #Definimos 'e-mail' separadamente pois ele sera único , utilizado para o login
    email = models.EmailField(unique=True)

            #Informamos ao Django para usar o email como campo de login, em cez do 'username'
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    def __str__(self):
        return self.email


#
# 2. MAPEAMENTO DAS SUAS CLASSES DO C (O seu Diagrama)
#

class Aluno(models.Model):
    # Aqui está a "mágica": Ligamos o Aluno ao Usuário base.
    # Cada Aluno É um Usuário.
    # on_delete=models.CASCADE: Se o Usuário for deletado, o Aluno também é.
    # primary_key=True: Diz que o próprio link para o Usuário é a chave de identificação.
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, primary_key=True)
    
    # Campos da sua struct 'Aluno' do código C
    matricula = models.CharField(max_length=20, unique=True)
    curso = models.CharField(max_length=100)
    
    # Campos de nota que adicionamos no C (usamos default=0.0)
    notaNP1 = models.FloatField(default=0.0, verbose_name="Nota NP1")
    notaNP2 = models.FloatField(default=0.0, verbose_name="Nota NP2")
    notaPIM = models.FloatField(default=0.0, verbose_name="Nota PIM")
    
    def __str__(self):
        # Isso ajuda a mostrar um nome legível no painel de admin
        return f"{self.usuario.first_name} {self.usuario.last_name} ({self.matricula})"

class Professor(models.Model):
    # Mesmo esquema: Cada Professor É um Usuário.
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, primary_key=True)
    
    # Campos da sua struct 'Professor'
    disciplina = models.CharField(max_length=100)
    
    def __str__(self):
        return f"{self.usuario.first_name} {self.usuario.last_name}"

class Administrador(models.Model):
    # Mesmo esquema: Cada Administrador É um Usuário.
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, primary_key=True)
    
    # Campos da sua struct 'Administrador'
    funcao = models.CharField(max_length=100)
    
    def __str__(self):
        return f"{self.usuario.first_name} ({self.funcao})"
    
# ... (deixe as classes Usuario, Aluno, Professor acima desta) ...

# Exemplo da classe 'Notas'
class Notas(models.Model):
    # 'related_name="notas"' permite que a gente encontre as notas de um aluno
    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name="notas") 

    # 'Notas: float'
    nota_valor = models.FloatField() 

    # 'Relatorio: string'
    relatorio_desc = models.TextField(blank=True, null=True) 

    data = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Nota {self.nota_valor} para {self.aluno.usuario.username}"
    
    ## MODELO PARA O CASO DE USO "MATERIAL DE AULA"
#
class Material(models.Model):
    # Campos do seu diagrama
    titulo = models.CharField(max_length=200)
    texto = models.TextField(verbose_name="Conteúdo do Material")

    # O diagrama pede 'data', vamos usar auto_now_add=True
    data_upload = models.DateTimeField(auto_now_add=True)

    # Vínculo lógico: Qual professor fez o upload?
    # related_name='materiais_criados' permite encontrar o material a partir do professor
    professor = models.ForeignKey(Professor, on_delete=models.SET_NULL, null=True, related_name='materiais_criados')

    def __str__(self):
        return self.titulo


##  MODELO PARA O CASO DE USO "PAGAMENTOS"
#
class Pagamentos(models.Model):
    # Campos do seu diagrama
    # (idPagamento é criado automaticamente como 'id')
    valor = models.FloatField()
    status = models.CharField(max_length=50, default="Pendente")
    data_vencimento = models.DateField(verbose_name="Data de Vencimento")

    # Vínculo lógico: Este pagamento pertence a qual aluno?
    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE, related_name='pagamentos')

    # Quem lançou este pagamento?
    lancado_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, related_name='pagamentos_lancados')

    def __str__(self):
        return f"Pagamento de R$ {self.valor} para {self.aluno.usuario.username} ({self.status})"