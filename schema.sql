DROP TABLE IF EXISTS item_venda, venda, produto, funcionario, cliente, fornecedor, categoria, usuario CASCADE;

CREATE TABLE usuario (
 id_usuario INTEGER GENERATED ALWAYS AS IDENTITY,
 nome VARCHAR(120) NOT NULL,
 email VARCHAR(100) NOT NULL,
 senha_hash VARCHAR(100) NOT NULL,
 CONSTRAINT pk_usuario PRIMARY KEY (id_usuario),
 CONSTRAINT uq_usuario_email UNIQUE (email)
);

CREATE TABLE categoria (
 id_categoria INTEGER GENERATED ALWAYS AS IDENTITY,
 nome_categoria VARCHAR(80) NOT NULL,
 descricao TEXT NOT NULL,
 id_usuario INTEGER NOT NULL,
 CONSTRAINT pk_categoria PRIMARY KEY (id_categoria),
 CONSTRAINT uq_categoria_nome UNIQUE (id_usuario, nome_categoria),
 CONSTRAINT fk_categoria_usuario FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario)
 ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE fornecedor (
 id_fornecedor INTEGER GENERATED ALWAYS AS IDENTITY,
 nome_fantasia VARCHAR(120) NOT NULL,
 cnpj VARCHAR(20) NOT NULL,
 telefone VARCHAR(20) NOT NULL,
 id_usuario INTEGER NOT NULL,
 CONSTRAINT pk_fornecedor PRIMARY KEY (id_fornecedor),
 CONSTRAINT uq_fornecedor_cnpj UNIQUE (id_usuario, cnpj),
 CONSTRAINT fk_fornecedor_usuario FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario)
 ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE cliente (
 id_cliente INTEGER GENERATED ALWAYS AS IDENTITY,
 nome VARCHAR(120) NOT NULL,
 telefone VARCHAR(20) NOT NULL,
 endereco VARCHAR(150) NOT NULL,
 email VARCHAR(100) NOT NULL,
 id_usuario INTEGER NOT NULL,
 CONSTRAINT pk_cliente PRIMARY KEY (id_cliente),
 CONSTRAINT fk_cliente_usuario FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario)
 ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE funcionario (
 id_funcionario INTEGER GENERATED ALWAYS AS IDENTITY,
 nome VARCHAR(120) NOT NULL,
 cargo VARCHAR(60) NOT NULL,
 telefone VARCHAR(20) NOT NULL,
 cpf VARCHAR(20) NOT NULL,
 id_usuario INTEGER NOT NULL,
 CONSTRAINT pk_funcionario PRIMARY KEY (id_funcionario),
 CONSTRAINT uq_funcionario_cpf UNIQUE (id_usuario, cpf),
 CONSTRAINT fk_funcionario_usuario FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario)
 ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE produto (
 id_produto INTEGER GENERATED ALWAYS AS IDENTITY,
 nome VARCHAR(120) NOT NULL,
 descricao TEXT NOT NULL,
 preco NUMERIC(10,2) NOT NULL,
 qtd_estoque INTEGER NOT NULL DEFAULT 0,
 id_categoria INTEGER NOT NULL,
 id_fornecedor INTEGER NOT NULL,
 id_usuario INTEGER NOT NULL,
 CONSTRAINT pk_produto PRIMARY KEY (id_produto),
 CONSTRAINT ck_produto_preco CHECK (preco >= 0),
 CONSTRAINT ck_produto_estoque CHECK (qtd_estoque >= 0),
 CONSTRAINT fk_produto_categoria FOREIGN KEY (id_categoria) REFERENCES categoria (id_categoria)
 ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT fk_produto_fornecedor FOREIGN KEY (id_fornecedor) REFERENCES fornecedor (id_fornecedor)
 ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT fk_produto_usuario FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario)
 ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE venda (
 id_venda INTEGER GENERATED ALWAYS AS IDENTITY,
 data_venda DATE NOT NULL DEFAULT CURRENT_DATE,
 horario TIME NOT NULL DEFAULT CURRENT_TIME,
 valor_total NUMERIC(10,2) NOT NULL DEFAULT 0,
 id_cliente INTEGER NOT NULL,
 id_funcionario INTEGER NOT NULL,
 id_usuario INTEGER NOT NULL,
 CONSTRAINT pk_venda PRIMARY KEY (id_venda),
 CONSTRAINT ck_venda_valor CHECK (valor_total >= 0),
 CONSTRAINT fk_venda_cliente FOREIGN KEY (id_cliente) REFERENCES cliente (id_cliente)
 ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT fk_venda_funcionario FOREIGN KEY (id_funcionario) REFERENCES funcionario (id_funcionario)
 ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT fk_venda_usuario FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario)
 ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE item_venda (
 id_venda INTEGER NOT NULL,
 id_produto INTEGER NOT NULL,
 quantidade INTEGER NOT NULL,
 preco_unitario NUMERIC(10,2) NOT NULL,
 CONSTRAINT pk_item_venda PRIMARY KEY (id_venda, id_produto),
 CONSTRAINT ck_item_quantidade CHECK (quantidade > 0),
 CONSTRAINT ck_item_preco CHECK (preco_unitario >= 0),
 CONSTRAINT fk_item_venda_venda FOREIGN KEY (id_venda) REFERENCES venda (id_venda)
 ON UPDATE CASCADE ON DELETE CASCADE,
 CONSTRAINT fk_item_venda_produto FOREIGN KEY (id_produto) REFERENCES produto (id_produto)
 ON UPDATE CASCADE ON DELETE RESTRICT
);
