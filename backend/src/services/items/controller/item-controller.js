import ItemRepositories from '../repositories/item-repositories.js';
import response from '../../../utils/response.js';
import NotFoundError from '../../../exceptions/not-found-error.js';

export const getItems = async (req, res, next) => {
  try {
    const items = await ItemRepositories.list(req.validated);
    return response(res, 200, items);
  } catch (error) {
    return next(error);
  }
};

export const createItem = async (req, res, next) => {
  try {
    const item = await ItemRepositories.create(req.validated);
    return response(res, 201, 'Barang berhasil ditambahkan', item);
  } catch (error) {
    return next(error);
  }
};

export const updateItem = async (req, res, next) => {
  try {
    const item = await ItemRepositories.update(req.params.id, req.validated);
    if (!item) throw new NotFoundError('Barang tidak ditemukan');
    return response(res, 200, 'Barang berhasil diperbarui', item);
  } catch (error) {
    return next(error);
  }
};

export const deleteItem = async (req, res, next) => {
  try {
    const item = await ItemRepositories.delete(req.params.id);
    if (!item) throw new NotFoundError('Barang tidak ditemukan');
    return response(res, 200, 'Barang berhasil dihapus', { id: item.id });
  } catch (error) {
    return next(error);
  }
};
