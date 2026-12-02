-- ====================================================================
-- PROJETO DE GESTÃO FINANCEIRA PESSOAL E FAMILIAR
-- Arquivo: 03_consultas_gestao.sql
-- SGBD: PostgreSQL
-- Descrição: Consultas estratégicas que respondem exatamente às dores do usuário:
--            1. Fluxo de caixa mensal (Ganho vs Gasto vs Saldo)
--            2. Total de Gastos Obrigatórios (Fixos)
--            3. Alertas de Contas a Vencer nos Próximos 5 Dias
--            4. Saldo Disponível para Lazer no Mês
--            5. Onde cortar gastos obsoletos e supérfluos
-- ====================================================================

-- --------------------------------------------------------------------
-- 1. QUANTO GANHEI E QUANTO GASTEI NO MÊS? (FLUXO DE CAIXA)
-- --------------------------------------------------------------------
WITH total_receitas AS (
    SELECT 
        TO_CHAR(data_recebimento, 'YYYY-MM') AS mes_ano,
        SUM(valor) AS receita_total
    FROM receitas
    GROUP BY TO_CHAR(data_recebimento, 'YYYY-MM')
),
total_despesas AS (
    SELECT 
        TO_CHAR(data_vencimento, 'YYYY-MM') AS mes_ano,
        SUM(valor) AS despesa_total,
        SUM(CASE WHEN status = 'Pago' THEN valor ELSE 0 END) AS total_ja_pago,
        SUM(CASE WHEN status = 'Pendente' THEN valor ELSE 0 END) AS total_a_pagar
    FROM despesas
    GROUP BY TO_CHAR(data_vencimento, 'YYYY-MM')
)
SELECT 
    r.mes_ano,
    r.receita_total,
    d.despesa_total,
    d.total_ja_pago,
    d.total_a_pagar,
    (r.receita_total - d.despesa_total) AS saldo_liquido_mes
FROM total_receitas r
LEFT JOIN total_despesas d ON r.mes_ano = d.mes_ano;


-- --------------------------------------------------------------------
-- 2. QUAIS GASTOS SÃO OBRIGATÓRIOS (ESSENCIAIS)?
-- Lista e soma tudo o que não pode faltar para manter a casa funcionando
-- --------------------------------------------------------------------
SELECT 
    d.descricao AS conta_obrigatoria,
    c.nome AS categoria,
    d.valor,
    d.data_vencimento,
    d.status
FROM despesas d
INNER JOIN categorias c ON d.id_categoria = c.id_categoria
WHERE c.tipo = 'Essencial/Obrigatório'
ORDER BY d.data_vencimento;


-- --------------------------------------------------------------------
-- 3. ALERTA DE VENCIMENTO: CONTAS A PAGAR NOS PRÓXIMOS 5 DIAS
-- (Esta query será usada diretamente pelo script de alerta no Telegram/WhatsApp)
-- --------------------------------------------------------------------
SELECT 
    d.id_despesa,
    d.descricao,
    d.valor,
    d.data_vencimento,
    (d.data_vencimento - CURRENT_DATE) AS dias_restantes,
    c.nome AS categoria
FROM despesas d
INNER JOIN categorias c ON d.id_categoria = c.id_categoria
WHERE d.status = 'Pendente'
  AND d.data_vencimento BETWEEN CURRENT_DATE AND (CURRENT_DATE + INTERVAL '7 days')
ORDER BY d.data_vencimento ASC;


-- --------------------------------------------------------------------
-- 4. QUANTO PODEMOS GASTAR COM LAZER ESTE MÊS? (LIMITE SEGURO)
-- Compara o limite estipulado com o gasto real em Lazer/Estilo de Vida
-- --------------------------------------------------------------------
WITH gastos_lazer AS (
    SELECT 
        TO_CHAR(d.data_vencimento, 'YYYY-MM') AS mes_ano,
        COALESCE(SUM(d.valor), 0) AS total_gasto_lazer
    FROM despesas d
    INNER JOIN categorias c ON d.id_categoria = c.id_categoria
    WHERE c.tipo = 'Lazer/Estilo de Vida'
    GROUP BY TO_CHAR(d.data_vencimento, 'YYYY-MM')
)
SELECT 
    lim.mes_ano,
    lim.limite_lazer,
    COALESCE(gl.total_gasto_lazer, 0) AS gasto_atual_lazer,
    (lim.limite_lazer - COALESCE(gl.total_gasto_lazer, 0)) AS saldo_restante_para_lazer,
    ROUND(
        (COALESCE(gl.total_gasto_lazer, 0) / lim.limite_lazer) * 100, 2
    ) AS percentual_utilizado
FROM limites_orcamento lim
LEFT JOIN gastos_lazer gl ON lim.mes_ano = gl.mes_ano;


-- --------------------------------------------------------------------
-- 5. ONDE POSSO CORTAR GASTOS OBSOLETOS / SUPÉRFLUOS?
-- Agrupa despesas por categoria de Lazer/Estilo de Vida para identificar ralos de dinheiro
-- --------------------------------------------------------------------
SELECT 
    c.nome AS categoria_lazer,
    COUNT(d.id_despesa) AS quantidade_compras,
    SUM(d.valor) AS valor_total,
    ROUND(
        (SUM(d.valor) / (SELECT SUM(valor) FROM despesas)) * 100, 2
    ) AS representatividade_no_orcamento_pct
FROM despesas d
INNER JOIN categorias c ON d.id_categoria = c.id_categoria
WHERE c.tipo = 'Lazer/Estilo de Vida'
GROUP BY c.nome
ORDER BY valor_total DESC;
