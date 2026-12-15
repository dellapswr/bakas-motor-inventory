import 'dotenv/config';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createDatabasePool } from '../database/pool.js';

const scriptDirectory = path.dirname(fileURLToPath(import.meta.url));
const datasetDirectory = path.resolve(
  scriptDirectory,
  '..',
  '..',
  'data',
  'synthetic',
);

function parseCsv(content, fileName) {
  const rows = [];
  let row = [];
  let field = '';
  let quoted = false;

  for (let index = 0; index < content.length; index += 1) {
    const character = content[index];

    if (quoted) {
      if (character === '"' && content[index + 1] === '"') {
        field += '"';
        index += 1;
      } else if (character === '"') {
        quoted = false;
      } else {
        field += character;
      }
    } else if (character === '"' && field.length === 0) {
      quoted = true;
    } else if (character === ',') {
      row.push(field);
      field = '';
    } else if (character === '\n' || character === '\r') {
      if (character === '\r' && content[index + 1] === '\n') index += 1;
      row.push(field);
      if (row.some((value) => value !== '')) rows.push(row);
      row = [];
      field = '';
    } else {
      field += character;
    }
  }

  if (quoted) throw new Error(`${fileName} berisi kutip CSV yang tidak tertutup`);
  if (field.length > 0 || row.length > 0) {
    row.push(field);
    if (row.some((value) => value !== '')) rows.push(row);
  }

  const [headers, ...records] = rows;
  if (!headers || headers.length === 0) throw new Error(`${fileName} kosong`);

  return records.map((values, index) => {
    if (values.length !== headers.length) {
      throw new Error(`${fileName} baris ${index + 2} memiliki jumlah kolom yang tidak sesuai`);
    }
    return Object.fromEntries(headers.map((header, column) => [header, values[column]]));
  });
}

async function loadCsv(fileName) {
  const content = await readFile(path.join(datasetDirectory, fileName), 'utf8');
  return parseCsv(content.replace(/^\uFEFF/, ''), fileName);
}

function requireInteger(value, label, { minimum = 0 } = {}) {
  const number = Number(value);
  if (!Number.isSafeInteger(number) || number < minimum) {
    throw new Error(`${label} harus berupa bilangan bulat >= ${minimum}`);
  }
  return number;
}

function requireMoney(value, label) {
  const number = Number(value);
  if (!Number.isFinite(number) || number < 0) {
    throw new Error(`${label} harus berupa angka tidak negatif`);
  }
  return number;
}

async function loadAndValidateDataset() {
  const [items, transactions, summary] = await Promise.all([
    loadCsv('synthetic_sparepart_items.csv'),
    loadCsv('synthetic_sparepart_transactions.csv'),
    loadCsv('synthetic_sparepart_summary.csv'),
  ]);
  const itemsBySku = new Map();
  const summaryBySku = new Map();
  const transactionIds = new Set();
  const stockChanges = new Map();

  for (const [index, item] of items.entries()) {
    if (item.data_source_type !== 'SYNTHETIC_DUMMY') {
      throw new Error(`Barang baris ${index + 2} bukan data SYNTHETIC_DUMMY`);
    }
    if (!item.item_id || !item.item_name || !item.category || !item.unit) {
      throw new Error(`Data barang baris ${index + 2} tidak lengkap`);
    }
    if (itemsBySku.has(item.item_id)) throw new Error(`SKU duplikat: ${item.item_id}`);
    itemsBySku.set(item.item_id, item);
    stockChanges.set(item.item_id, requireInteger(item.opening_stock, `${item.item_id}.opening_stock`));
  }

  for (const [index, row] of summary.entries()) {
    if (row.data_source_type !== 'SYNTHETIC_DUMMY' || summaryBySku.has(row.item_id)) {
      throw new Error(`Ringkasan baris ${index + 2} tidak valid`);
    }
    summaryBySku.set(row.item_id, row);
  }
  if (itemsBySku.size !== summaryBySku.size) {
    throw new Error('Jumlah barang dan baris ringkasan tidak sama');
  }

  for (const [index, transaction] of transactions.entries()) {
    const label = `Transaksi baris ${index + 2}`;
    if (
      transaction.data_source_type !== 'SYNTHETIC_DUMMY'
      || transactionIds.has(transaction.transaction_id)
      || !itemsBySku.has(transaction.item_id)
      || !/^\d{4}-\d{2}-\d{2}$/.test(transaction.tx_date)
    ) {
      throw new Error(`${label} memiliki sumber, ID, barang, atau tanggal yang tidak valid`);
    }
    transactionIds.add(transaction.transaction_id);
    const quantity = requireInteger(transaction.quantity, `${label}.quantity`, { minimum: 1 });
    if (!['IN', 'OUT'].includes(transaction.tx_type)) {
      throw new Error(`${label}.tx_type harus IN atau OUT`);
    }
    const direction = transaction.tx_type === 'IN' ? 1 : -1;
    stockChanges.set(
      transaction.item_id,
      stockChanges.get(transaction.item_id) + direction * quantity,
    );
  }

  for (const [sku, item] of itemsBySku) {
    const stockSummary = summaryBySku.get(sku);
    if (!stockSummary || stockSummary.item_name !== item.item_name) {
      throw new Error(`Ringkasan tidak cocok untuk SKU ${sku}`);
    }
    const reportedStock = requireInteger(stockSummary.current_stock, `${sku}.current_stock`);
    if (stockChanges.get(sku) !== reportedStock) {
      throw new Error(`Stok hasil transaksi tidak cocok dengan ringkasan untuk ${sku}`);
    }
    requireInteger(item.min_stock_threshold, `${sku}.min_stock_threshold`);
    requireMoney(item.cost_price, `${sku}.cost_price`);
    requireMoney(item.selling_price, `${sku}.selling_price`);
  }

  return { items: [...itemsBySku.values()], transactions, summaryBySku };
}

async function importDataset() {
  const dataset = await loadAndValidateDataset();
  const pool = createDatabasePool();
  const client = await pool.connect();

  try {
    await client.query('BEGIN');
    await client.query('LOCK TABLE items, transactions IN EXCLUSIVE MODE');
    const existing = await client.query(
      'SELECT name FROM items WHERE name = ANY($1::text[])',
      [dataset.items.map((item) => item.item_name)],
    );
    if (existing.rows.length > 0) {
      throw new Error(
        `Nama barang dataset sudah ada di database (${existing.rows[0].name}); impor dibatalkan untuk mencegah duplikasi.`,
      );
    }

    const itemIdsBySku = new Map();
    for (const item of dataset.items) {
      let categoryResult = await client.query(
        `INSERT INTO categories(name) VALUES($1)
         ON CONFLICT (name) DO NOTHING
         RETURNING id`,
        [item.category],
      );
      if (!categoryResult.rows[0]) {
        categoryResult = await client.query('SELECT id FROM categories WHERE name = $1', [item.category]);
      }
      const summary = dataset.summaryBySku.get(item.item_id);
      const itemResult = await client.query(
        `INSERT INTO items(name, category_id, unit, stock, min_stock, cost_price, selling_price)
         VALUES($1, $2, $3, $4, $5, $6, $7)
         RETURNING id`,
        [
          item.item_name,
          categoryResult.rows[0].id,
          item.unit,
          requireInteger(summary.current_stock, `${item.item_id}.current_stock`),
          requireInteger(item.min_stock_threshold, `${item.item_id}.min_stock_threshold`),
          requireMoney(item.cost_price, `${item.item_id}.cost_price`),
          requireMoney(item.selling_price, `${item.item_id}.selling_price`),
        ],
      );
      itemIdsBySku.set(item.item_id, itemResult.rows[0].id);
    }

    for (const transaction of dataset.transactions) {
      const item = dataset.items.find(({ item_id }) => item_id === transaction.item_id);
      const unitCost = requireMoney(item.cost_price, `${item.item_id}.cost_price`);
      const quantity = requireInteger(transaction.quantity, `${transaction.transaction_id}.quantity`, {
        minimum: 1,
      });
      await client.query(
        `INSERT INTO transactions(user_id, item_id, type, quantity, total_cost, transaction_date)
         VALUES(NULL, $1, $2, $3, $4, $5)`,
        [
          itemIdsBySku.get(transaction.item_id),
          transaction.tx_type,
          quantity,
          Math.round(unitCost * quantity * 100) / 100,
          transaction.tx_date,
        ],
      );
    }

    await client.query('COMMIT');
    console.log(
      `Imported ${dataset.items.length} synthetic items and ${dataset.transactions.length} transactions.`,
    );
    console.log('Transaction costs use each item master cost_price; source CSV has no per-transaction price.');
  } catch (error) {
    await client.query('ROLLBACK');
    throw error;
  } finally {
    client.release();
    await pool.end();
  }
}

importDataset().catch((error) => {
  console.error(`Synthetic dataset import failed: ${error.message}`);
  process.exitCode = 1;
});
