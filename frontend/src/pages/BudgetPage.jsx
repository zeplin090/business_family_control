import { useEffect, useState } from 'react';
import { apiClient } from '../api/axios';
import TransactionModal from '../components/TransactionModal';
import BudgetLimitModal from '../components/BudgetLimitModal';

export default function BudgetPage() {
  // Состояния для данных и загрузки
  const [budgetData, setBudgetData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isAdmin, setIsAdmin] = useState(false);
  
  // Состояние для управления модальными окнами
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingCategory, setEditingCategory] = useState(null);

  // Выносим функцию загрузки отдельно, чтобы вызывать ее и при старте, и после добавления транзакции
  const fetchBudget = async () => {
    try {
      const response = await apiClient.get('/budget/progress');
      setBudgetData(response.data);
    } catch (error) {
      console.error('Ошибка загрузки бюджета:', error);
    } finally {
      setLoading(false);
    }
  };

  // Загружаем данные и роль пользователя при монтировании компонента
  useEffect(() => {
    fetchBudget();
    apiClient.get('/auth/me')
      .then((res) => setIsAdmin(res.data.role === 'admin'))
      .catch((error) => console.error('Ошибка загрузки профиля:', error));
  }, []);

  const handleTransactionSuccess = () => {
    // Эта функция сработает после успешного сохранения транзакции.
    // Заново запрашиваем данные с бэкенда, чтобы обновить прогресс-бары.
    fetchBudget(); 
    console.log("Данные успешно обновлены");
  };

  // Показываем загрузку только при первичном рендере (когда данных еще нет)
  if (loading && !budgetData) return <div className="p-8 text-center">Загрузка данных...</div>;

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <div className="flex flex-col sm:flex-row justify-between items-center mb-6 gap-4">
        <h1 className="text-2xl font-bold">Бюджет на текущий месяц</h1>
        
        {/* Кнопка открытия модалки */}
        <button 
          onClick={() => setIsModalOpen(true)}
          className="bg-blue-600 text-white px-4 py-2 rounded shadow hover:bg-blue-700"
        >
          + Добавить операцию
        </button>
      </div>
      
      {/* Рендер прогресс-баров */}
      <div className="space-y-6">
        {budgetData?.progress_bars?.map((item) => (
          <div key={item.category_id} className="bg-white p-4 rounded-lg shadow">
            <div className="flex justify-between items-center mb-2 gap-2">
              <span className="font-semibold">{item.category_name}</span>
              <div className="flex items-center gap-3">
                <span className="text-gray-600">
                  {item.spent} / {item.monthly_limit} ₽
                </span>
                {isAdmin && (
                  <button
                    type="button"
                    onClick={() => setEditingCategory(item)}
                    className="px-2.5 py-1 text-xs font-medium bg-gray-100 hover:bg-gray-200 text-gray-700 rounded border border-gray-300 transition-colors"
                  >
                    Изменить
                  </button>
                )}
              </div>
            </div>
            
            {/* Прогресс-бар */}
            <div className="w-full bg-gray-200 rounded-full h-4">
              <div 
                className={`h-4 rounded-full ${item.percentage >= 90 ? 'bg-red-500' : 'bg-blue-500'}`}
                style={{ width: `${Math.min(item.percentage, 100)}%` }}
              ></div>
            </div>
            
            {item.percentage >= 100 && (
              <p className="text-red-500 text-sm mt-2">Лимит превышен на {item.remaining * -1} ₽!</p>
            )}
          </div>
        ))}

        {(!budgetData?.progress_bars || budgetData.progress_bars.length === 0) && (
          <p className="text-gray-500 text-center py-4">Нет данных о бюджетах на этот месяц.</p>
        )}
      </div>

      {/* Внедрение компонента модального окна */}
      <TransactionModal 
        isOpen={isModalOpen} 
        onClose={() => setIsModalOpen(false)} 
        onSuccess={handleTransactionSuccess} 
      />

      {/* Модальное окно изменения лимита бюджета */}
      <BudgetLimitModal
        isOpen={editingCategory !== null}
        category={editingCategory}
        onClose={() => setEditingCategory(null)}
        onSuccess={fetchBudget}
      />
    </div>
  );
}