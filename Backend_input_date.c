/* Version 2.0
 * ARQUIVO: cadastro.c
 * OBJETIVO: Módulo de cadastro em C com IDs e Matrículas dinâmicos.
 * - IDs persistem após fechar o programa.
 * - Matrícula gerada automaticamente (ex: M2025-101).
 * - Confirmação de cadastro exibida no terminal.
 * - Adicionado cadastro de notas NP1, NP2 e PIM.
 *
 * PARA COMPILAR:
 * gcc cadastro.c cJSON.c -o cadastro -lm
 *
 * PARA EXECUTAR:
 * ./cadastro
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h> // Necessário para gerar a matrícula com o ano
#include "cJSON.h"

// Define os tamanhos máximos
#define MAX_NOME 100
#define MAX_MATRICULA 20
#define MAX_EMAIL 100
#define MAX_CURSO 50
#define MAX_DISCIPLINA 50
#define MAX_FUNCAO 50
#define MAX_BUFFER 256

// --- SENHA DE ACESSO RESTRITO ---
#define ADMIN_SENHA "admin123"

/* --- CONTADORES GLOBAIS PARA IDs --- */
// (Serão inicializados pela função inicializar_sistema)
int g_proximoIdAluno = 1;
int g_proximoIdProfessor = 1;
int g_proximoIdAdm = 1;


/* --- ESTRUTURAS BASEADAS NO DIAGRAMA de CLASSES --- */

// --- MODIFICADO ---
// Adicionado campos para as notas
typedef struct {
    int idAluno;
    char nome[MAX_NOME];
    char matricula[MAX_MATRICULA];
    char email[MAX_EMAIL];
    char curso[MAX_CURSO];
    float notaNP1; // Adicionado
    float notaNP2; // Adicionado
    float notaPIM; // Adicionado
} Aluno;

typedef struct {
    int idProfessor;
    char nome[MAX_NOME];
    char disciplina[MAX_DISCIPLINA];
} Professor;

typedef struct {
    int idAdm;
    char nome[MAX_NOME];
    char funcao[MAX_FUNCAO];
} Administrador;


/* --- FUNÇÕES AUXILIARES DE ENTRADA --- */
void ler_string(char *buffer, int tamanho) {
    fgets(buffer, tamanho, stdin);
    buffer[strcspn(buffer, "\n")] = '\0';
}

int ler_int() {
    char buffer[MAX_BUFFER];
    fgets(buffer, sizeof(buffer), stdin);
    return atoi(buffer);
}

// --- ADICIONADO ---
// Função para ler um float
float ler_float() {
    char buffer[MAX_BUFFER];
    fgets(buffer, sizeof(buffer), stdin);
    return atof(buffer); // atof = ASCII to float
}


/* --- FUNÇÕES DE CONVERSÃO PARA JSON --- */

// --- MODIFICADO ---
// Adiciona as notas ao objeto JSON
cJSON *json_from_aluno(const Aluno *a) {
    cJSON *obj = cJSON_CreateObject();
    cJSON_AddStringToObject(obj, "tipo", "aluno");
    cJSON_AddNumberToObject(obj, "idAluno", a->idAluno);
    cJSON_AddStringToObject(obj, "nome", a->nome);
    cJSON_AddStringToObject(obj, "matricula", a->matricula);
    cJSON_AddStringToObject(obj, "email", a->email);
    cJSON_AddStringToObject(obj, "curso", a->curso);
    
    // Adicionando as notas
    cJSON_AddNumberToObject(obj, "notaNP1", a->notaNP1);
    cJSON_AddNumberToObject(obj, "notaNP2", a->notaNP2);
    cJSON_AddNumberToObject(obj, "notaPIM", a->notaPIM);
    
    return obj;
}

cJSON *json_from_prof(const Professor *p) {
    cJSON *obj = cJSON_CreateObject();
    cJSON_AddStringToObject(obj, "tipo", "professor");
    cJSON_AddNumberToObject(obj, "idProfessor", p->idProfessor);
    cJSON_AddStringToObject(obj, "nome", p->nome);
    cJSON_AddStringToObject(obj, "disciplina", p->disciplina);
    return obj;
}

cJSON *json_from_admin(const Administrador *adm) {
    cJSON *obj = cJSON_CreateObject();
    cJSON_AddStringToObject(obj, "tipo", "administrador");
    cJSON_AddNumberToObject(obj, "idAdm", adm->idAdm);
    cJSON_AddStringToObject(obj, "nome", adm->nome);
    cJSON_AddStringToObject(obj, "funcao", adm->funcao);
    return obj;
}


/*
 * FUNÇÃO DE INICIALIZAÇÃO
 * Lê o 'dados.json' existente para carregar os contadores de ID.
 * Isso garante que os IDs sejam persistentes.
 */
cJSON *inicializar_sistema() {
    FILE *fp = fopen("dados.json", "r");
    if (fp == NULL) {
        // Arquivo não existe, primeira execução.
        printf("[INFO] Nenhum 'dados.json' encontrado. Iniciando novo banco de dados.\n");
        return cJSON_CreateArray();
    }

    // Arquivo existe, vamos ler e carregar os dados
    char *buffer = NULL;
    long tamanho_arquivo;

    fseek(fp, 0, SEEK_END);
    tamanho_arquivo = ftell(fp);
    fseek(fp, 0, SEEK_SET);

    buffer = (char *)malloc(tamanho_arquivo + 1);
    if (buffer == NULL) {
        fprintf(stderr, "Erro critico: Falha ao alocar memoria para ler o JSON.\n");
        exit(1);
    }
    
    fread(buffer, 1, tamanho_arquivo, fp);
    fclose(fp);
    buffer[tamanho_arquivo] = '\0';

    cJSON *root = cJSON_Parse(buffer);
    if (root == NULL) {
        fprintf(stderr, "Erro critico: Falha ao parsear 'dados.json'. Arquivo pode estar corrompido.\n");
        free(buffer);
        return cJSON_CreateArray(); // Retorna um array vazio para evitar mais erros
    }
    
    // Itera pelo JSON para encontrar os maiores IDs
    int maxIdAluno = 0, maxIdProf = 0, maxIdAdm = 0;
    cJSON *item = NULL;
    
    cJSON_ArrayForEach(item, root) {
        cJSON *tipo_json = cJSON_GetObjectItem(item, "tipo");
        if (tipo_json == NULL || !cJSON_IsString(tipo_json)) continue;
        
        char *tipo = tipo_json->valuestring;

        if (strcmp(tipo, "aluno") == 0) {
            int id = cJSON_GetObjectItem(item, "idAluno")->valueint;
            if (id > maxIdAluno) maxIdAluno = id;
        } else if (strcmp(tipo, "professor") == 0) {
            int id = cJSON_GetObjectItem(item, "idProfessor")->valueint;
            if (id > maxIdProf) maxIdProf = id;
        } else if (strcmp(tipo, "administrador") == 0) {
            int id = cJSON_GetObjectItem(item, "idAdm")->valueint;
            if (id > maxIdAdm) maxIdAdm = id;
        }
    }

    // Define os próximos IDs disponíveis
    g_proximoIdAluno = maxIdAluno + 1;
    g_proximoIdProfessor = maxIdProf + 1;
    g_proximoIdAdm = maxIdAdm + 1;

    printf("[INFO] Sistema inicializado. %d registros carregados.\n", cJSON_GetArraySize(root));
    printf("[INFO] Proximos IDs: Aluno(%d), Professor(%d), Admin(%d)\n", g_proximoIdAluno, g_proximoIdProfessor, g_proximoIdAdm);

    free(buffer);
    return root; // Retorna o JSON carregado
}


/* --- FUNÇÃO PRINCIPAL --- */

int main(void) {
    int opcao;
    char senha_digitada[MAX_BUFFER];
    
    // Pega o ano atual para a matrícula
    time_t t = time(NULL);
    struct tm tm = *localtime(&t);
    int ano_atual = tm.tm_year + 1900;

    // Carrega IDs existentes e o JSON
    cJSON *root = inicializar_sistema();

    while (1) {
        printf("\n--- Modulo de Cadastro (Linguagem C) ---\n");
        printf("1) Cadastrar Aluno\n");
        printf("2) Cadastrar Professor\n");
        printf("3) Cadastrar Administrador (Restrito)\n");
        printf("4) Salvar dados em 'dados.json' e Sair\n");
        printf("Escolha uma opcao: ");

        opcao = ler_int();

        // --- BLOCO 'if (opcao == 1)' TOTALMENTE MODIFICADO ---
        if (opcao == 1) {
            Aluno a;
            printf("\n-- Cadastro de Aluno --\n");
            
            // --- INÍCIO DA GERAÇÃO DINÂMICA ---
            a.idAluno = g_proximoIdAluno;
            sprintf(a.matricula, "M%d-%d", ano_atual, a.idAluno);
            // --- FIM DA GERAÇÃO DINÂMICA ---
            
            // 3. Coleta de dados do usuário
            printf("Nome: ");
            ler_string(a.nome, sizeof(a.nome));
            printf("Email: ");
            ler_string(a.email, sizeof(a.email));
            printf("Curso: ");
            ler_string(a.curso, sizeof(a.curso));
            
            // 4. --- ADICIONADO: Coleta das notas ---
            printf("Nota NP1: ");
            a.notaNP1 = ler_float();
            printf("Nota NP2: ");
            a.notaNP2 = ler_float();
            printf("Nota PIM: ");
            a.notaPIM = ler_float();

            // 5. --- ADICIONADO: Salvar no JSON e confirmar (Estava faltando no seu original) ---
            cJSON *j = json_from_aluno(&a);
            cJSON_AddItemToArray(root, j);

            printf("\n[ALUNO CADASTRADO COM SUCESSO]\n");
            printf("  ID Gerado:   %d\n", a.idAluno);
            printf("  Matricula:   %s\n", a.matricula);
            printf("  Nome:        %s\n", a.nome);
            printf("  Email:       %s\n", a.email);
            printf("  Curso:       %s\n", a.curso);
            printf("  Nota NP1:    %.2f\n", a.notaNP1);
            printf("  Nota NP2:    %.2f\n", a.notaNP2);
            printf("  Nota PIM:    %.2f\n", a.notaPIM);
            
            g_proximoIdAluno++; // Incrementa o ID para o próximo
        }
        else if (opcao == 2) {
            Professor p;
            printf("\n-- Cadastro de Professor --\n");
            
            p.idProfessor = g_proximoIdProfessor; // ID Dinâmico
            
            printf("Nome: ");
            ler_string(p.nome, sizeof(p.nome));
            printf("Disciplina: ");
            ler_string(p.disciplina, sizeof(p.disciplina));

            cJSON *j = json_from_prof(&p);
            cJSON_AddItemToArray(root, j);
            
            printf("\n[PROFESSOR CADASTRADO COM SUCESSO]\n");
            printf("  ID Gerado:   %d\n", p.idProfessor);
            printf("  Nome:        %s\n", p.nome);
            printf("  Disciplina:  %s\n", p.disciplina);
            
            g_proximoIdProfessor++;
        }
        else if (opcao == 3) {
            printf("\n-- Acesso Restrito: Administrador --\n");
            printf("Digite a senha de administrador: ");
            ler_string(senha_digitada, sizeof(senha_digitada));

            if (strcmp(senha_digitada, ADMIN_SENHA) == 0) {
                printf("Acesso permitido.\n");
                Administrador adm;
                printf("\n-- Cadastro de Administrador --\n");
                
                adm.idAdm = g_proximoIdAdm; // ID Dinâmico

                printf("Nome: ");
                ler_string(adm.nome, sizeof(adm.nome));
                printf("Funcao: ");
                ler_string(adm.funcao, sizeof(adm.funcao));

                cJSON *j = json_from_admin(&adm);
                cJSON_AddItemToArray(root, j);
                
                printf("\n[ADMINISTRADOR CADASTRADO COM SUCESSO]\n");
                printf("  ID Gerado: %d\n", adm.idAdm);
                printf("  Nome:      %s\n", adm.nome);
                printf("  Funcao:    %s\n", adm.funcao);
                
                g_proximoIdAdm++;
            } else {
                printf("\n[ERRO] Senha incorreta! Acesso negado.\n");
            }
        }
        else if (opcao == 4) {
            // Salvar no arquivo e sair
            char *str = cJSON_Print(root);
            FILE *fp = fopen("dados.json", "w"); // "w" para sobrescrever o arquivo com os dados novos
            if (!fp) {
                fprintf(stderr, "Erro ao abrir arquivo para escrita.\n");
                cJSON_free(str);
                cJSON_Delete(root);
                return 1;
            }
            fprintf(fp, "%s\n", str);
            fclose(fp);
            cJSON_free(str);
            printf("Dados salvos com sucesso em 'dados.json'\n");
            break; // Sai do loop
        }
        else {
            printf("Opcao invalida. Tente novamente.\n");
        }
    }

    cJSON_Delete(root);
    return 0;
}