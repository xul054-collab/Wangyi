-- 1. 收入结构：在线音乐占比、会员订阅占在线音乐比例
SELECT period,
       online_music_100m, social_ent_100m,
       ROUND(100.0 * online_music_100m / (online_music_100m + social_ent_100m), 1) AS online_share_pct,
       ROUND(100.0 * subscription_100m / online_music_100m, 1)                    AS sub_in_online_pct
FROM revenue_annual
WHERE total_100m IS NOT NULL;

-- 2. 社交娱乐收入同比（窗口函数 LAG）
SELECT period, social_ent_100m,
       ROUND(100.0 * (social_ent_100m / LAG(social_ent_100m) OVER (ORDER BY period) - 1), 1) AS social_yoy_pct,
       ROUND(100.0 * (subscription_100m / LAG(subscription_100m) OVER (ORDER BY period) - 1), 1) AS sub_yoy_pct
FROM revenue_annual
WHERE total_100m IS NOT NULL;

-- 3. 2026H1 vs 2025H1：新增收入、新增毛利与新增销售费用对比
SELECT ROUND(c.total_100m - p.total_100m, 2)               AS delta_revenue,
       ROUND(c.gross_profit_100m - p.gross_profit_100m, 2) AS delta_gross_profit,
       ROUND(c.sm_expense_100m - p.sm_expense_100m, 2)     AS delta_sm_expense,
       ROUND(c.operating_profit_100m - p.operating_profit_100m, 2) AS delta_operating_profit,
       ROUND(100.0 * c.sm_expense_100m / c.total_100m, 1)  AS sm_ratio_2026h1_pct,
       ROUND(100.0 * p.sm_expense_100m / p.total_100m, 1)  AS sm_ratio_2025h1_pct
FROM half_year c
JOIN half_year p ON p.period = '2025H1'
WHERE c.period = '2026H1';

-- 4. 2023 付费率（子查询取两个指标）
SELECT ROUND(100.0 * (SELECT value FROM users_2023 WHERE metric LIKE '%付费用户%') / 1000
             / (SELECT value FROM users_2023 WHERE metric LIKE '%月活%'), 1) AS pay_rate_2023_pct;

-- 5. 收入变化归因：各业务对总收入变化的贡献（百分点）
SELECT d.item,
       ROUND(d.h1_2026 - d.h1_2025, 3) AS delta_100m,
       ROUND(100.0 * (d.h1_2026 - d.h1_2025) / t.h1_2025, 2) AS contribution_pp
FROM half_year_detail d
CROSS JOIN (SELECT h1_2025 FROM half_year_detail WHERE item = '总收入') t
WHERE d.item IN ('会员订阅', '其他在线音乐（广告、数字专辑等）', '社交娱乐及其他')
ORDER BY contribution_pp DESC;

-- 6. 营业利润变化桥：毛利、销售费用、其他收入，剩余项倒推
WITH x AS (SELECT item, h1_2026 - h1_2025 AS delta FROM half_year_detail)
SELECT ROUND((SELECT delta FROM x WHERE item = '营业利润'), 3)        AS d_operating_profit,
       ROUND((SELECT delta FROM x WHERE item = '毛利'), 3)            AS d_gross_profit,
       ROUND(-(SELECT delta FROM x WHERE item = '销售及市场费用'), 3)  AS d_sm_effect,
       ROUND((SELECT delta FROM x WHERE item = '其他收入'), 3)        AS d_other_income,
       ROUND((SELECT delta FROM x WHERE item = '营业利润')
           - (SELECT delta FROM x WHERE item = '毛利')
           + (SELECT delta FROM x WHERE item = '销售及市场费用')
           - (SELECT delta FROM x WHERE item = '其他收入'), 3)        AS d_residual;
