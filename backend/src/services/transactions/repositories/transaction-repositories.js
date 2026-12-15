import { createDatabasePool } from '../../../database/pool.js';
import NotFoundError from '../../../exceptions/not-found-error.js';
import ClientError from '../../../exceptions/client-error.js';

class TransactionRepositories {
  constructor() {
    this.pool = createDatabasePool();
  }

  async batchCreate({ userId, type, transactionDate, items }) {
    const client = await this.pool.connect();
    const processed = [];
    try {
      await client.query('BEGIN');
      for (const item of items) {
        const itemResult = await client.query(
          `SELECT i.id, i.name, i.stock, i.cost_price
           FROM items i WHERE i.id = $1 FOR UPDATE`,
          [item.item_id],
        );
        if (!itemResult.rows.length) {
          throw new NotFoundError(`Barang dengan id ${item.item_id} tidak ditemukan`);
        }

        const current = itemResult.rows[0];
        const oldStock = Number(current.stock);
        const oldCost = Number(current.cost_price);
        let totalCost;
        let updatedCostPrice;
        let updatedStock;

        if (type === 'IN') {
          totalCost = Number(item.total_cost);
          updatedStock = oldStock + item.quantity;
          updatedCostPrice = updatedStock === 0
            ? 0
            : ((oldStock * oldCost) + totalCost) / updatedStock;
          updatedCostPrice = Math.round(updatedCostPrice * 100) / 100;
          await client.query(
            'UPDATE items SET stock=$1, cost_price=$2, updated_at=CURRENT_TIMESTAMP WHERE id=$3',
            [updatedStock, updatedCostPrice, item.item_id],
          );
        } else {
          if (item.quantity > oldStock) {
            throw new ClientError(`Stok barang ${current.name} tidak mencukupi`);
          }
          updatedStock = oldStock - item.quantity;
          totalCost = Math.round(item.quantity * oldCost * 100) / 100;
          await client.query(
            'UPDATE items SET stock=$1, updated_at=CURRENT_TIMESTAMP WHERE id=$2',
            [updatedStock, item.item_id],
          );
        }

        const transactionResult = await client.query(
          `INSERT INTO transactions(user_id, item_id, type, quantity, total_cost, transaction_date)
           VALUES($1,$2,$3,$4,$5,$6) RETURNING id`,
          [userId, item.item_id, type, item.quantity, totalCost, transactionDate],
        );

        const record = {
          id: transactionResult.rows[0].id,
          item_id: item.item_id,
          item_name: current.name,
          quantity: item.quantity,
          total_cost: totalCost,
          updated_stock: updatedStock,
        };
        if (type === 'IN') record.updated_cost_price = updatedCostPrice;
        processed.push(record);
      }
      await client.query('COMMIT');
      return processed;
    } catch (error) {
      await client.query('ROLLBACK');
      throw error;
    } finally {
      client.release();
    }
  }

  async list() {
    const result = await this.pool.query(
      `SELECT t.id, t.item_id, i.name AS item_name, t.type, t.quantity,
              t.total_cost, t.transaction_date, t.created_at
       FROM transactions t
       JOIN items i ON i.id = t.item_id
       ORDER BY t.created_at DESC, t.id DESC`,
    );
    return result.rows.map((row) => ({
      ...row,
      quantity: Number(row.quantity),
      total_cost: Number(row.total_cost),
    }));
  }
}

export default new TransactionRepositories();
