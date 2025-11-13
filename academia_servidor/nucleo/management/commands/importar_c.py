# Em: nucleo/management/commands/importar_c.py
import json
from django.core.management.base import BaseCommand
from nucleo.models import Usuario, Aluno, Professor
from django.utils import timezone

# Nome do arquivo gerado pelo seu programa C
ARQUIVO_C_JSON = '../dados.json' #  arquivo na raiz do projeto Django

class Command(BaseCommand):
    help = 'Lê o arquivo dados.json gerado pelo C e cadastra os usuários no Django.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS(f'Iniciando importação de {ARQUIVO_C_JSON}...'))

        try:
            with open(ARQUIVO_C_JSON, 'r', encoding='utf-8') as f:
                dados = json.load(f)
        except FileNotFoundError:
            self.stderr.write(self.style.ERROR(f'Arquivo {ARQUIVO_C_JSON} não encontrado!'))
            return
        except json.JSONDecodeError:
            self.stderr.write(self.style.ERROR('Erro ao decodificar o JSON.'))
            return

        total = 0
        criados = 0

        for item in dados:
            total += 1
            tipo = item.get('tipo')
            nome_completo = item.get('nome', 'Nome Padrão')
            # Tenta dividir o nome em primeiro e último
            partes_nome = nome_completo.split(' ', 1)
            first_name = partes_nome[0]
            last_name = partes_nome[1] if len(partes_nome) > 1 else ''

            try:
                if tipo == 'aluno':
                    email = item.get('email')
                    if not email:
                        self.stderr.write(f'Aluno {nome_completo} sem email. Pulando.')
                        continue

                    # Cria o Usuário base
                    usuario, created = Usuario.objects.get_or_create(
                        email=email,
                        defaults={
                            'username': email, # Usamos email como username
                            'first_name': first_name,
                            'last_name': last_name,
                            'role': 'aluno',
                        }
                    )
                    
                    # Cria o Aluno (perfil)
                    if created:
                        Aluno.objects.create(
                            usuario=usuario,
                            matricula=item.get('matricula'),
                            curso=item.get('curso')
                        )
                        criados += 1
                    
                elif tipo == 'professor':
                    # Professores precisam de um email para login
                    email = f"prof.{nome_completo.replace(' ', '.').lower()}@academia.com"
                    
                    usuario, created = Usuario.objects.get_or_create(
                        email=email,
                        defaults={
                            'username': email,
                            'first_name': first_name,
                            'last_name': last_name,
                            'role': 'professor',
                        }
                    )
                    
                    if created:
                        Professor.objects.create(
                            usuario=usuario,
                            disciplina=item.get('disciplina')
                        )
                        criados += 1

                # ... (Pode adicionar a lógica para 'administrador' aqui) ...

            except Exception as e:
                self.stderr.write(f'Erro ao importar item {item}: {e}')

        self.stdout.write(self.style.SUCCESS(f'Importação concluída! {criados} de {total} registros foram criados.'))