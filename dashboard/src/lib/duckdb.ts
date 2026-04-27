import duckdb from 'duckdb';
import path from 'path';

const DB_PATH = path.resolve(process.cwd(), '../ecommerce.duckdb');
const db = new duckdb.Database(DB_PATH, duckdb.OPEN_READONLY);

export function query(sql: string): Promise<any[]> {
  return new Promise((resolve, reject) => {
    db.all(sql, (err, res) => {
      if (err) {
        console.error("DuckDB Query Error:", err);
        reject(err);
      }
      resolve(res);
    });
  });
}
