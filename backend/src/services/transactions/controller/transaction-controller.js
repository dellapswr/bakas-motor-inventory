import TransactionRepositories from '../repositories/transaction-repositories.js';
import response from '../../../utils/response.js';

export const createTransactions = async (req, res, next) => {
  try {
    const { type, items } = req.validated;
    const transactionDate = String(req.validated.transaction_date).slice(0, 10);
    const transactions = await TransactionRepositories.batchCreate({
      userId: req.user.id,
      type,
      transactionDate,
      items,
    });
    const typeLabel = type === 'IN' ? 'barang masuk (IN)' : 'barang keluar (OUT)';
    return response(res, 201, `Berhasil memproses ${transactions.length} transaksi ${typeLabel}`, {
      type,
      transaction_date: transactionDate,
      total_processed: transactions.length,
      transactions,
    });
  } catch (error) {
    return next(error);
  }
};

export const getTransactions = async (req, res, next) => {
  try {
    const transactions = await TransactionRepositories.list();
    return response(res, 200, transactions);
  } catch (error) {
    return next(error);
  }
};
