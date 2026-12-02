-- ====================================================================
-- PROJETO DE GESTÃO FINANCEIRA PESSOAL E FAMILIAR
-- Arquivo: 02_seed_inicial.sql
-- SGBD: PostgreSQL
-- Descrição: Categorias pré-configuradas e dados de teste realistas
-- ====================================================================

-- 1. Cadastro das Categorias Padronizadas
INSERT INTO categorias (nome, tipo, descricao) VALUES
-- Essenciais / Obrigatórios
('Moradia (Aluguel/Condomínio/IPTU)', 'Essencial/Obrigatório', 'Custos fixos indispensáveis do lar'),
('Contas Básicas (Luz/Água/Gás/Internet)', 'Essencial/Obrigatório', 'Serviços essenciais de utilidade pública'),
('Alimentação (Supermercado e Feira)', 'Essencial/Obrigatório', 'Alimentação base da família'),
('Saúde e Farmácia', 'Essencial/Obrigatório', 'Consultas, exames, remédios e planos de saúde'),
('Transporte e Combustível', 'Essencial/Obrigatório', 'Manutenção veicular, gasolina e passagens'),
('Educação e Cursos', 'Essencial/Obrigatório', 'Mensalidades, materiais escolares e cursos'),

-- Lazer / Estilo de Vida (Onde ocorrem os cortes de gastos obsoletos)
('Restaurantes e Delivery (iFood)', 'Lazer/Estilo de Vida', 'Refeições fora de casa e entregas'),
('Lazer, Passeios e Viagens', 'Lazer/Estilo de Vida', 'Cinema, saídas no fim de semana, passeios em família'),
('Assinaturas e Streaming', 'Lazer/Estilo de Vida', 'Netflix, Spotify, Amazon Prime e serviços recorrentes'),
('Compras Pessoais e Supérfluos', 'Lazer/Estilo de Vida', 'Roupas, eletrônicos não essenciais e compras impulsivas'),

-- Investimento / Poupança
('Reserva de Emergência e Investimentos', 'Investimento', 'Aportes mensais para o futuro e rendimento passivo'),

-- Receitas / Entradas
('Salário Principal', 'Receita', 'Remuneração mensal fixa'),
('Renda Extra e Freelances', 'Receita', 'Projetos paralelos e consultorias');


-- 2. Limite Orçamentário do Mês Atual (Referência Outubro/2026)
INSERT INTO limites_orcamento (mes_ano, limite_lazer, meta_guardar_investir) VALUES
('2026-10', 800.00, 1500.00);


-- 3. Entradas de Receita do Mês
INSERT INTO receitas (descricao, valor, data_recebimento, origem, id_categoria) VALUES
('Salário Mensal', 7500.00, '2026-10-05', 'Emprego CLT', (SELECT id_categoria FROM categorias WHERE nome = 'Salário Principal')),
('Projeto Freelance Dados', 1200.00, '2026-10-10', 'Consultoria', (SELECT id_categoria FROM categorias WHERE nome = 'Renda Extra e Freelances'));


-- 4. Contas e Despesas do Mês (Obrigatórias vs Lazer / Pendentes vs Pagas)
INSERT INTO despesas (descricao, valor, data_vencimento, data_pagamento, status, recorrente, observacao, id_categoria) VALUES
-- Obrigatórias já Pagas
('Aluguel do Imóvel', 2200.00, '2026-10-10', '2026-10-09', 'Pago', TRUE, 'Pago com antecedência', (SELECT id_categoria FROM categorias WHERE nome = 'Moradia (Aluguel/Condomínio/IPTU)')),
('Supermercado Compra do Mês', 1150.00, '2026-10-06', '2026-10-06', 'Pago', FALSE, 'Compras gerais no atacado', (SELECT id_categoria FROM categorias WHERE nome = 'Alimentação (Supermercado e Feira)')),

-- Obrigatórias a VENCER (Contas que precisam de alerta!)
('Energia Elétrica (Enel/Copel)', 210.00, '2026-10-15', NULL, 'Pendente', TRUE, 'Conta com vencimento próximo', (SELECT id_categoria FROM categorias WHERE nome = 'Contas Básicas (Luz/Água/Gás/Internet)')),
('Internet Fibra Óptica', 129.90, '2026-10-16', NULL, 'Pendente', TRUE, 'Débito ou boleto', (SELECT id_categoria FROM categorias WHERE nome = 'Contas Básicas (Luz/Água/Gás/Internet)')),
('Condomínio', 480.00, '2026-10-20', NULL, 'Pendente', TRUE, 'Boleto bancário', (SELECT id_categoria FROM categorias WHERE nome = 'Moradia (Aluguel/Condomínio/IPTU)')),
('Combustível / Abastecimento', 180.00, '2026-10-18', NULL, 'Pendente', FALSE, 'Tanque do carro', (SELECT id_categoria FROM categorias WHERE nome = 'Transporte e Combustível')),

-- Despesas de Lazer / Supérfluos (Para controlar o limite de lazer)
('iFood Jantar Sexta', 95.00, '2026-10-07', '2026-10-07', 'Pago', FALSE, 'Delivery pizza', (SELECT id_categoria FROM categorias WHERE nome = 'Restaurantes e Delivery (iFood)')),
('Passeio Shopping / Cinema Família', 180.00, '2026-10-11', '2026-10-11', 'Pago', FALSE, 'Ingressos + pipoca', (SELECT id_categoria FROM categorias WHERE nome = 'Lazer, Passeios e Viagens')),
('Assinatura Streaming (Netflix + Spotify)', 79.80, '2026-10-14', NULL, 'Pendente', TRUE, 'Cartão de crédito', (SELECT id_categoria FROM categorias WHERE nome = 'Assinaturas e Streaming')),

-- Aporte em Investimento
('Aporte em Renda Fixa / Tesouro', 1500.00, '2026-10-08', '2026-10-08', 'Pago', TRUE, 'Meta financeira cumprida', (SELECT id_categoria FROM categorias WHERE nome = 'Reserva de Emergência e Investimentos'));
