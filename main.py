from contextlib import contextmanager
from decimal import Decimal, InvalidOperation

import psycopg2
from psycopg2 import errors

import auth
import crud
import produtos
import vendas

TITULOS = {
    "categoria": "Categorias",
    "fornecedor": "Fornecedores",
    "cliente": "Clientes",
    "funcionario": "Funcionários",
}


@contextmanager
def tratar_erros():
    try:
        yield
    except errors.UniqueViolation:
        print("Já existe um registro com esses dados.")
    except errors.ForeignKeyViolation:
        print("Registro em uso por outros dados, operação não permitida.")
    except (psycopg2.Error, ValueError) as erro:
        print(f"Erro: {erro}")


def ler_int(mensagem):
    while True:
        try:
            return int(input(mensagem))
        except ValueError:
            print("Digite um número inteiro.")


def ler_decimal(mensagem):
    while True:
        try:
            return Decimal(input(mensagem).replace(",", "."))
        except InvalidOperation:
            print("Digite um valor numérico.")


def mostrar(linhas):
    if not linhas:
        print("Nenhum registro encontrado.")
    for linha in linhas:
        print(" | ".join(str(coluna) for coluna in linha))


def menu_tabela(tabela, id_usuario):
    campos = crud.TABELAS[tabela]["campos"]
    while True:
        print(f"\n--- {TITULOS[tabela]} ---")
        print("1. Listar\n2. Buscar\n3. Cadastrar\n4. Atualizar\n5. Excluir\n0. Voltar")
        opcao = input("Opção: ")
        with tratar_erros():
            if opcao == "1":
                mostrar(crud.listar(tabela, id_usuario))
            elif opcao == "2":
                mostrar(crud.listar(tabela, id_usuario, input("Buscar por nome: ")))
            elif opcao == "3":
                valores = [input(f"{campo}: ") for campo in campos]
                crud.criar(tabela, id_usuario, valores)
                print("Cadastrado com sucesso.")
            elif opcao == "4":
                id_registro = ler_int("ID do registro: ")
                valores = [input(f"{campo}: ") for campo in campos]
                if crud.atualizar(tabela, id_usuario, id_registro, valores):
                    print("Atualizado com sucesso.")
                else:
                    print("Registro não encontrado.")
            elif opcao == "5":
                if crud.excluir(tabela, id_usuario, ler_int("ID do registro: ")):
                    print("Excluído com sucesso.")
                else:
                    print("Registro não encontrado.")
            elif opcao == "0":
                return
            else:
                print("Opção inválida.")


def ler_dados_produto(id_usuario):
    print("\nCategorias:")
    mostrar(crud.listar("categoria", id_usuario))
    print("\nFornecedores:")
    mostrar(crud.listar("fornecedor", id_usuario))
    nome = input("Nome: ")
    descricao = input("Descrição: ")
    preco = ler_decimal("Preço: ")
    estoque = ler_int("Quantidade em estoque: ")
    id_categoria = ler_int("ID da categoria: ")
    id_fornecedor = ler_int("ID do fornecedor: ")
    return nome, descricao, preco, estoque, id_categoria, id_fornecedor


def menu_produtos(id_usuario):
    while True:
        print("\n--- Produtos ---")
        print("1. Listar\n2. Buscar\n3. Cadastrar\n4. Atualizar\n5. Excluir\n0. Voltar")
        opcao = input("Opção: ")
        with tratar_erros():
            if opcao == "1":
                mostrar(produtos.listar(id_usuario))
            elif opcao == "2":
                mostrar(produtos.listar(id_usuario, input("Buscar por nome: ")))
            elif opcao == "3":
                dados = ler_dados_produto(id_usuario)
                if produtos.criar(id_usuario, *dados):
                    print("Produto cadastrado com sucesso.")
                else:
                    print("Categoria ou fornecedor inválido.")
            elif opcao == "4":
                id_produto = ler_int("ID do produto: ")
                dados = ler_dados_produto(id_usuario)
                if produtos.atualizar(id_usuario, id_produto, *dados):
                    print("Produto atualizado com sucesso.")
                else:
                    print("Produto, categoria ou fornecedor inválido.")
            elif opcao == "5":
                if produtos.excluir(id_usuario, ler_int("ID do produto: ")):
                    print("Produto excluído com sucesso.")
                else:
                    print("Produto não encontrado.")
            elif opcao == "0":
                return
            else:
                print("Opção inválida.")


def registrar_venda(id_usuario):
    print("\nClientes:")
    mostrar(crud.listar("cliente", id_usuario))
    id_cliente = ler_int("ID do cliente: ")
    print("\nFuncionários:")
    mostrar(crud.listar("funcionario", id_usuario))
    id_funcionario = ler_int("ID do funcionário: ")
    print("\nProdutos:")
    mostrar(produtos.listar(id_usuario))
    itens = {}
    while True:
        id_produto = ler_int("ID do produto (0 para finalizar): ")
        if id_produto == 0:
            break
        quantidade = ler_int("Quantidade: ")
        itens[id_produto] = itens.get(id_produto, 0) + quantidade
    id_venda = vendas.registrar(id_usuario, id_cliente, id_funcionario, list(itens.items()))
    print(f"Venda {id_venda} registrada com sucesso.")


def menu_vendas(id_usuario):
    while True:
        print("\n--- Vendas ---")
        print("1. Listar\n2. Ver itens de uma venda\n3. Registrar venda\n4. Excluir venda\n0. Voltar")
        opcao = input("Opção: ")
        with tratar_erros():
            if opcao == "1":
                mostrar(vendas.listar(id_usuario))
            elif opcao == "2":
                mostrar(vendas.itens(id_usuario, ler_int("ID da venda: ")))
            elif opcao == "3":
                registrar_venda(id_usuario)
            elif opcao == "4":
                if vendas.excluir(id_usuario, ler_int("ID da venda: ")):
                    print("Venda excluída e estoque devolvido.")
                else:
                    print("Venda não encontrada.")
            elif opcao == "0":
                return
            else:
                print("Opção inválida.")


def menu_principal(id_usuario):
    tabelas = {"1": "categoria", "2": "fornecedor", "3": "cliente", "4": "funcionario"}
    while True:
        print("\n=== MENU PRINCIPAL ===")
        print("1. Categorias\n2. Fornecedores\n3. Clientes\n4. Funcionários")
        print("5. Produtos\n6. Vendas\n0. Sair da conta")
        opcao = input("Opção: ")
        if opcao in tabelas:
            menu_tabela(tabelas[opcao], id_usuario)
        elif opcao == "5":
            menu_produtos(id_usuario)
        elif opcao == "6":
            menu_vendas(id_usuario)
        elif opcao == "0":
            return
        else:
            print("Opção inválida.")


def main():
    while True:
        print("\n=== AFETUAR ===\n1. Login\n2. Cadastrar usuário\n0. Sair")
        opcao = input("Opção: ")
        with tratar_erros():
            if opcao == "1":
                id_usuario = auth.login(input("E-mail: "), input("Senha: "))
                if id_usuario:
                    menu_principal(id_usuario)
                else:
                    print("E-mail ou senha inválidos.")
            elif opcao == "2":
                nome = input("Nome: ")
                email = input("E-mail: ")
                senha = input("Senha (mínimo 6 caracteres): ")
                if len(senha) < 6:
                    print("Senha muito curta.")
                else:
                    auth.cadastrar_usuario(nome, email, senha)
                    print("Usuário cadastrado com sucesso.")
            elif opcao == "0":
                break
            else:
                print("Opção inválida.")


if __name__ == "__main__":
    main()
