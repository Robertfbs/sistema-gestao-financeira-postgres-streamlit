-- ====================================================================
-- PROJETO DE GESTÃO FINANCEIRA PESSOAL E FAMILIAR
-- Arquivo: 01_schema_financeiro.sql
-- SGBD: PostgreSQL
-- Descrição: Estrutura relacional para fluxo de caixa, controle de contas,
--            orçamento para lazer e alertas de vencimento.
-- ====================================================================

-- 1. Limpeza preventiva das tabelas (ordem reversa de dependência)
DROP TABLE IF EXISTS despesas CASCADE;
DROP TABLE IF EXISTS receitas CASCADE;
DROP TABLE IF EXISTS limites_orcamento CASCADE;
DROP TABLE IF EXISTS categorias CASCADE;

-- --------------------------------------------------------------------
-- 2. Tabela de Categorias
-- Classifica tudo em: Essencial/Obrigatório, Lazer/Estilo de Vida, Investimento e Receita
-- --------------------------------------------------------------------
CREATE TABLE categorias (
    id_categoria SERIAL PRIMARY KEY,
    nome VARCHAR(60) NOT NULL UNIQUE,
    tipo VARCHAR(50) NOT NULL CHECK (tipo IN ('Essencial/Obrigatório', 'Lazer/Estilo de Vida', 'Investimento', 'Receita')),
    descricao VARCHAR(150)
);

-- --------------------------------------------------------------------
-- 3. Tabela de Receitas (Ganhos do Mês)
-- Registra salários, comissões, freelas, rendimentos, etc.
-- --------------------------------------------------------------------
CREATE TABLE receitas (
    id_receita SERIAL PRIMARY KEY,
    descricao VARCHAR(100) NOT NULL,
    valor NUMERIC(10, 2) NOT NULL CHECK (valor > 0),
    data_recebimento DATE NOT NULL,
    origem VARCHAR(50), -- Ex: 'Salário Principal', 'Renda Extra', 'Dividendos'
    id_categoria INT NOT NULL REFERENCES categorias(id_categoria)
);

-- --------------------------------------------------------------------
-- 4. Tabela de Despesas (Contas a Pagar e Gastos do Dia a Dia)
-- Permite saber se a conta é obrigatória/fixa, data de vencimento e se já foi paga
-- --------------------------------------------------------------------
CREATE TABLE despesas (
    id_despesa SERIAL PRIMARY KEY,
    descricao VARCHAR(100) NOT NULL,
    valor NUMERIC(10, 2) NOT NULL CHECK (valor > 0),
    data_vencimento DATE NOT NULL,
    data_pagamento DATE, -- Fica NULL até o momento em que você pagar
    status VARCHAR(20) NOT NULL DEFAULT 'Pendente' CHECK (status IN ('Pendente', 'Pago', 'Atrasado')),
    recorrente BOOLEAN NOT NULL DEFAULT FALSE, -- Se repete todo mês (Ex: Aluguel, Internet)
    observacao VARCHAR(150),
    id_categoria INT NOT NULL REFERENCES categorias(id_categoria)
);

-- --------------------------------------------------------------------
-- 5. Tabela de Metas e Limites Orçamentários Mensais
-- Define o teto de gastos para lazer e a meta de investimento para o mês
-- --------------------------------------------------------------------
CREATE TABLE limites_orcamento (
    id_limite SERIAL PRIMARY KEY,
    mes_ano CHAR(7) NOT NULL UNIQUE, -- Formato 'AAAA-MM' (Ex: '2026-10')
    limite_lazer NUMERIC(10, 2) NOT NULL DEFAULT 0.00,
    meta_guardar_investir NUMERIC(10, 2) NOT NULL DEFAULT 0.00
);

-- Índices estratégicos para performance em consultas de datas e vencimentos
CREATE INDEX idx_despesas_vencimento ON despesas (data_vencimento);
CREATE INDEX idx_despesas_status ON despesas (status);
CREATE INDEX idx_receitas_data ON receitas (data_recebimento);
