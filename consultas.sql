SELECT p.id_produto, p.nome, p.preco, p.qtd_estoque, c.nome_categoria, f.nome_fantasia
FROM produto p
INNER JOIN categoria c ON c.id_categoria = p.id_categoria
INNER JOIN fornecedor f ON f.id_fornecedor = p.id_fornecedor
ORDER BY p.nome;

SELECT v.id_venda, v.data_venda, v.horario, c.nome AS cliente, f.nome AS funcionario, v.valor_total
FROM venda v
INNER JOIN cliente c ON c.id_cliente = v.id_cliente
INNER JOIN funcionario f ON f.id_funcionario = v.id_funcionario
ORDER BY v.data_venda DESC, v.horario DESC;

SELECT v.id_venda, p.nome AS produto, i.quantidade, i.preco_unitario,
       i.quantidade * i.preco_unitario AS subtotal
FROM item_venda i
INNER JOIN venda v ON v.id_venda = i.id_venda
INNER JOIN produto p ON p.id_produto = i.id_produto
ORDER BY v.id_venda, p.nome;

SELECT id_produto, nome, preco
FROM produto
WHERE LOWER(nome) LIKE LOWER('%bolo%')
ORDER BY nome;

SELECT id_cliente, nome, email
FROM cliente
WHERE nome LIKE 'A%'
ORDER BY nome;
