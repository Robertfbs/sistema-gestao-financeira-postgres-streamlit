-- ====================================================================
-- PROJETO DE GESTÃO FINANCEIRA PESSOAL E FAMILIAR
-- Arquivo: 04_auditoria_e_integridade.sql
-- SGBD: PostgreSQL
-- Descrição: Script de diagnóstico para auditar contagem de registros,
--            verificar duplicidades e garantir integridade total.
-- ====================================================================

-- --------------------------------------------------------------------
-- 1. CONTAGEM GERAL DE REGISTROS POR TABELA
-- --------------------------------------------------------------------
SELECT 'categorias' AS tabela, COUNT(*) AS total_registros FROM categorias
UNION ALL
SELECT 'receitas' AS tabela, COUNT(*) AS total_registros FROM receitas
UNION ALL
SELECT 'despesas' AS tabela, COUNT(*) AS total_registros FROM despesas
UNION ALL
SELECT 'limites_orcamento' AS tabela, COUNT(*) AS total_registros FROM limites_orcamento;


-- --------------------------------------------------------------------
-- 2. VERIFICAÇÃO DE CATEGORIAS DUPLICADAS
-- (Deve retornar 0 linhas devido à restrição UNIQUE na coluna nome)
-- --------------------------------------------------------------------
SELECT 
    nome, 
    COUNT(*) AS ocorrencias
FROM categorias
GROUP BY nome
HAVING COUNT(*) > 1;


-- --------------------------------------------------------------------
-- 3. VERIFICAÇÃO DE DESPESAS POTENCIALMENTE DUPLICADAS
-- (Mesma descrição, mesmo valor e mesma data de vencimento)
-- --------------------------------------------------------------------
SELECT 
    descricao, 
    valor, 
    data_vencimento, 
    COUNT(*) AS qtd_repeticoes
FROM despesas
GROUP BY descricao, valor, data_vencimento
HAVING COUNT(*) > 1;


-- --------------------------------------------------------------------
-- 4. CONFERÊNCIA DE INTEGRIDADE REFERENCIAL (DESPESAS SEM CATEGORIA)
-- (Deve retornar 0 linhas)
-- --------------------------------------------------------------------
SELECT 
    d.id_despesa, 
    d.descricao, 
    d.id_categoria
FROM despesas d
LEFT JOIN categorias c ON d.id_categoria = c.id_categoria
WHERE c.id_categoria IS NULL;


-- --------------------------------------------------------------------
-- 5. RESUMO CONSOLIDADO DE OUTUBRO/2026 (VALORES ESPERADOS)
-- Esperado no Seed Inicial:
-- Receitas: R$ 8.700,00 (Salário 7500 + Freela 1200)
-- Despesas Totais: R$ 6.384,70 (incluindo aporte de 1500)
-- --------------------------------------------------------------------
SELECT 
    (SELECT COALESCE(SUM(valor), 0) FROM receitas WHERE TO_CHAR(data_recebimento, 'YYYY-MM') = '2026-10') AS total_receitas,
    (SELECT COALESCE(SUM(valor), 0) FROM despesas WHERE TO_CHAR(data_vencimento, 'YYYY-MM') = '2026-10') AS total_despesas,
    (SELECT COALESCE(SUM(valor), 0) FROM despesas WHERE status = 'Pago' AND TO_CHAR(data_vencimento, 'YYYY-MM') = '2026-10') AS total_pago,
    (SELECT COALESCE(SUM(valor), 0) FROM despesas WHERE status = 'Pendente' AND TO_CHAR(data_vencimento, 'YYYY-MM') = '2026-10') AS total_pendente;
