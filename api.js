const express = require('express');
const cors = require('cors');
const duckdb = require('duckdb');
const path = require('path');

const app = express();
app.use(cors());

// Fix for BigInt serialization issue with DuckDB
BigInt.prototype.toJSON = function() {
  return Number(this);
};

const db = new duckdb.Database(path.resolve(__dirname, 'ecommerce.duckdb'), duckdb.OPEN_READONLY);

app.get('/api/kpis', (req, res) => {
  db.all(`
    SELECT 
        SUM(revenue) AS total_revenue,
        SUM(profit) AS total_profit,
        COUNT(DISTINCT order_id) AS total_orders,
        SUM(revenue) / COUNT(DISTINCT order_id) AS avg_order_value
    FROM main.fct_sales
  `, (err, rows) => {
    if(err) return res.status(500).json({error: err.message});
    res.json(rows[0]);
  });
});

app.get('/api/trend', (req, res) => {
  db.all(`
    SELECT 
        date_trunc('month', order_date) AS month,
        SUM(revenue) AS revenue
    FROM main.fct_sales
    GROUP BY 1
    ORDER BY 1
  `, (err, rows) => {
    if(err) return res.status(500).json({error: err.message});
    res.json(rows);
  });
});

app.get('/api/products', (req, res) => {
  db.all(`
    SELECT 
        p.product_name,
        SUM(s.revenue) AS revenue
    FROM main.fct_sales s
    JOIN main.stg_products p ON s.product_id = p.product_id
    GROUP BY 1
    ORDER BY 2 DESC
    LIMIT 5
  `, (err, rows) => {
    if(err) return res.status(500).json({error: err.message});
    res.json(rows);
  });
});

app.listen(3001, () => console.log('Nexus Analytics API running on port 3001'));
