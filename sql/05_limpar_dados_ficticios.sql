-- ====================================================================
-- PROJETO DE GESTÃO FINANCEIRA PESSOAL E FAMILIAR
-- Arquivo: 05_limpar_dados_ficticios.sql
-- SGBD: PostgreSQL
-- Descrição: Limpa todos os lançamentos financeiros de teste
--            (despesas, receitas e metas de orçamento), mantendo
--            as categorias do sistema e a estrutura das tabelas intactas.
-- ====================================================================

-- 1. Limpa os lançamentos e reseta os contadores de ID para 1
TRUNCATE TABLE despesas, receitas, limites_orcamento RESTART IDENTITY;

-- 2. Verificação de integridade pós-limpeza:
-- despesas, receitas e limites devem retornar 0.
-- categorias deve retornar 13 (preservando o catálogo para o app).
SELECT 'despesas' AS tabela, COUNT(*) AS total FROM despesas
UNION ALL
SELECT 'receitas' AS tabela, COUNT(*) AS total FROM receitas
UNION ALL
SELECT 'limites_orcamento' AS tabela, COUNT(*) AS total FROM limites_orcamento
UNION ALL
SELECT 'categorias (preservadas)' AS tabela, COUNT(*) AS total FROM categorias;
