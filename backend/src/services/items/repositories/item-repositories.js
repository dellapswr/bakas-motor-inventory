import { createDatabasePool } from '../../../database/pool.js';
import ClientError from '../../../exceptions/client-error.js';

export class ItemRepositories {
  constructor(pool = createDatabasePool()) {
    this.pool = pool;
  }

  #formatItem(row) {
    if (!row) return null;
    return {
      ...row,
      cost_price: Number(row.cost_price),
      selling_price: Number(row.selling_price),
    };
  }

  async getCategoryByName(client, name) {
    const result = await client.query(
      'SELECT id, name FROM categories WHERE name = $1',
      [name],
    );
    return result.rows[0];
  }

  async findOrCreateCategory(client, name) {
    const inserted = await client.query(
      `INSERT INTO categories(name) VALUES($1)
       ON CONFLICT (name) DO NOTHING
       RETURNING id, name`,
      [name],
    );
    if (inserted.rows[0]) return inserted.rows[0];
    return this.getCategoryByName(client, name);
  }

  async list({ search, category_id } = {}) {
    const where = [];
    const values = [];

    if (search) {
      values.push(`%${search}%`);
      where.push(`i.name ILIKE $${values.length}`);
    }
    if (category_id) {
      values.push(category_id);
      where.push(`i.category_id = $${values.length}`);
    }

    const query = `
      SELECT i.id, i.name, i.category_id, c.name AS category_name,
             i.unit, i.stock, i.min_stock, i.cost_price, i.selling_price,
             i.updated_at
      FROM items i
      JOIN categories c ON c.id = i.category_id
      ${where.length ? `WHERE ${where.join(' AND ')}` : ''}
      ORDER BY i.id`;

    const result = await this.pool.query(query, values);
    return result.rows.map((row) => this.#formatItem(row));
  }

  async create(payload) {
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      const category = await this.findOrCreateCategory(client, payload.category_name);
      const result = await client.query(
        `INSERT INTO items(name, category_id, unit, stock, min_stock, cost_price, selling_price)
         VALUES($1, $2, $3, $4, $5, $6, $7)
         RETURNING id, name, category_id, unit, stock, min_stock, cost_price, selling_price, created_at`,
        [
          payload.name,
          category.id,
          payload.unit,
          payload.stock,
          payload.min_stock,
          payload.cost_price,
          payload.selling_price,
        ],
      );
      await client.query('COMMIT');

      return this.#formatItem({
        ...result.rows[0],
        category_name: category.name,
      });
    } catch (error) {
      await client.query('ROLLBACK');
      throw error;
    } finally {
      client.release();
    }
  }

  async getById(id) {
    const result = await this.pool.query(
      `SELECT i.id, i.name, i.category_id, c.name AS category_name,
              i.unit, i.stock, i.min_stock, i.cost_price, i.selling_price,
              i.created_at, i.updated_at
       FROM items i
       JOIN categories c ON c.id = i.category_id
       WHERE i.id = $1`,
      [id],
    );
    return this.#formatItem(result.rows[0]);
  }

  async update(id, payload) {
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');

      let categoryId;
      if (payload.category_name) {
        const category = await this.findOrCreateCategory(client, payload.category_name);
        categoryId = category.id;
      }

      const fields = [];
      const values = [];
      const add = (column, value) => {
        values.push(value);
        fields.push(`${column} = $${values.length}`);
      };

      if (payload.name !== undefined) add('name', payload.name);
      if (categoryId !== undefined) add('category_id', categoryId);
      if (payload.unit !== undefined) add('unit', payload.unit);
      if (payload.stock !== undefined) add('stock', payload.stock);
      if (payload.min_stock !== undefined) add('min_stock', payload.min_stock);
      if (payload.cost_price !== undefined) add('cost_price', payload.cost_price);
      if (payload.selling_price !== undefined) add('selling_price', payload.selling_price);

      if (fields.length === 0) {
        await client.query('COMMIT');
        return this.getById(id);
      }

      values.push(id);
      const result = await client.query(
        `UPDATE items
         SET ${fields.join(', ')}, updated_at = CURRENT_TIMESTAMP
         WHERE id = $${values.length}
         RETURNING id`,
        values,
      );
      await client.query('COMMIT');

      if (!result.rows[0]) return null;
      return this.getById(id);
    } catch (error) {
      await client.query('ROLLBACK');
      throw error;
    } finally {
      client.release();
    }
  }

  async delete(id) {
    const client = await this.pool.connect();
    let transactionStarted = false;

    try {
      await client.query('BEGIN');
      transactionStarted = true;

      const itemResult = await client.query(
        'SELECT id FROM items WHERE id = $1 FOR UPDATE',
        [id],
      );
      if (!itemResult.rows[0]) {
        await client.query('ROLLBACK');
        transactionStarted = false;
        return null;
      }

      const transactionResult = await client.query(
        'SELECT 1 FROM transactions WHERE item_id = $1 LIMIT 1',
        [id],
      );
      if (transactionResult.rows.length > 0) {
        throw new ClientError('Barang dengan riwayat transaksi tidak dapat dihapus', 409);
      }

      const result = await client.query(
        'DELETE FROM items WHERE id = $1 RETURNING id',
        [id],
      );
      await client.query('COMMIT');
      transactionStarted = false;
      return result.rows[0] || null;
    } catch (error) {
      if (transactionStarted) await client.query('ROLLBACK');
      throw error;
    } finally {
      client.release();
    }
  }
}

export default new ItemRepositories();