import { useState, useEffect } from 'react';
import { apiClient } from '../api/axios';

export default function BudgetLimitModal({ isOpen, category, onClose, onSuccess }) {
  const [limit, setLimit] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Подставляем текущий лимит при открытии модалки
  useEffect(() => {
    if (isOpen && category) {
      setLimit(category.monthly_limit !== null && category.monthly_limit !== undefined ? String(category.monthly_limit) : '');
      setError(null);
    }
  }, [isOpen, category]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    let parsedLimit = null;
    if (limit.trim() !== '') {
      parsedLimit = parseFloat(limit);
      if (isNaN(parsedLimit) || parsedLimit < 0) {
        setError('Лимит должен быть числом не меньше нуля');
        return;
      }
    }

    setLoading(true);
    try {
      await apiClient.patch(`/categories/${category.category_id}`, {
        monthly_limit: parsedLimit,
      });
      onSuccess();
      onClose();
    } catch (err) {
      if (err.message === 'Network Error') {
        setError('Отсутствует соединение с сервером. Проверьте интернет.');
      } else {
        setError(err.response?.data?.detail || 'Не удалось обновить лимит бюджета');
      }
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen || !category) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex justify-center items-center p-4">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-md overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200 flex justify-between items-center">
          <h3 className="text-lg font-semibold text-gray-900">Изменить бюджет</h3>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600">
            &#x2715;
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          {error && (
            <div className="bg-red-50 border-l-4 border-red-500 p-4">
              <p className="text-sm text-red-700">{error}</p>
            </div>
          )}

          <div>
            <p className="text-sm text-gray-500">Категория</p>
            <p className="text-base font-semibold text-gray-900">{category.category_name}</p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Месячный лимит (₽)</label>
            <input
              type="number"
              step="0.01"
              min="0"
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
              value={limit}
              onChange={(e) => setLimit(e.target.value)}
              placeholder="Без лимита"
            />
            <p className="mt-1 text-xs text-gray-500">
              Оставьте поле пустым, если хотите убрать лимит у категории.
            </p>
          </div>

          <div className="pt-4 flex justify-end gap-3">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 border border-gray-300 shadow-sm text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none"
            >
              Отмена
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50"
            >
              {loading ? 'Сохранение...' : 'Сохранить'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
