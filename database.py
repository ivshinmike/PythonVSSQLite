import sqlite3
import logging
from typing import Optional, List, Tuple, Any, Dict
from contextlib import contextmanager

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Database:
    """
    Класс для работы с базой данных SQLite3.
    
    Предоставляет методы для подключения, выполнения запросов,
    работы с транзакциями и управления данными.
    """
    
    def __init__(self, db_path: str):
        """
        Инициализация класса для работы с базой данных.
        
        Args:
            db_path: Путь к файлу базы данных SQLite
        """
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None
        logger.info(f"Инициализирован класс Database для базы данных: {db_path}")
    
    def connect(self) -> None:
        """
        Подключение к базе данных.
        
        Создает соединение с базой данных SQLite по указанному пути.
        """
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row  # Возвращает результаты как словари
            logger.info(f"Успешно подключено к базе данных: {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Ошибка при подключении к базе данных: {e}")
            raise
    
    def disconnect(self) -> None:
        """
        Отключение от базы данных.
        
        Закрывает соединение с базой данных, если оно было установлено.
        """
        if self.connection:
            try:
                self.connection.close()
                logger.info("Соединение с базой данных закрыто")
            except sqlite3.Error as e:
                logger.error(f"Ошибка при закрытии соединения: {e}")
            finally:
                self.connection = None
        else:
            logger.warning("Попытка закрыть несуществующее соединение")
    
    def __enter__(self):
        """
        Вход в контекстный менеджер.
        
        Returns:
            self: Экземпляр класса Database
        """
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Выход из контекстного менеджера.
        
        Args:
            exc_type: Тип исключения (если было)
            exc_val: Значение исключения (если было)
            exc_tb: Трассировка исключения (если было)
        """
        if exc_type is not None:
            logger.error(f"Произошла ошибка в контекстном менеджере: {exc_type.__name__}: {exc_val}")
            self.rollback()
        self.disconnect()
        return False  # Пропускаем исключение дальше
    
    def execute(self, query: str, parameters: Optional[Tuple] = None) -> sqlite3.Cursor:
        """
        Выполнение SQL запроса.
        
        Args:
            query: SQL запрос для выполнения
            parameters: Параметры для запроса (кортеж или None)
        
        Returns:
            sqlite3.Cursor: Курсор с результатами выполнения запроса
        """
        if not self.connection:
            logger.error("Нет соединения с базой данных. Вызовите метод connect()")
            raise sqlite3.ProgrammingError("База данных не подключена")
        
        try:
            logger.info(f"Выполнение запроса: {query}")
            if parameters:
                logger.info(f"Параметры запроса: {parameters}")
            cursor = self.connection.execute(query, parameters or ())
            return cursor
        except sqlite3.Error as e:
            logger.error(f"Ошибка при выполнении запроса: {e}")
            logger.error(f"Запрос: {query}")
            if parameters:
                logger.error(f"Параметры: {parameters}")
            raise
    
    def executemany(self, query: str, parameters_list: List[Tuple]) -> sqlite3.Cursor:
        """
        Выполнение SQL запроса для множества параметров.
        
        Args:
            query: SQL запрос для выполнения
            parameters_list: Список кортежей с параметрами для запроса
        
        Returns:
            sqlite3.Cursor: Курсор с результатами выполнения запроса
        """
        if not self.connection:
            logger.error("Нет соединения с базой данных. Вызовите метод connect()")
            raise sqlite3.ProgrammingError("База данных не подключена")
        
        try:
            logger.info(f"Выполнение запроса для {len(parameters_list)} наборов параметров: {query}")
            cursor = self.connection.executemany(query, parameters_list)
            return cursor
        except sqlite3.Error as e:
            logger.error(f"Ошибка при выполнении множественного запроса: {e}")
            logger.error(f"Запрос: {query}")
            raise
    
    def executescript(self, script: str) -> None:
        """
        Выполнение SQL скрипта с несколькими запросами.
        
        Args:
            script: SQL скрипт для выполнения
        """
        if not self.connection:
            logger.error("Нет соединения с базой данных. Вызовите метод connect()")
            raise sqlite3.ProgrammingError("База данных не подключена")
        
        try:
            logger.info("Выполнение SQL скрипта")
            self.connection.executescript(script)
        except sqlite3.Error as e:
            logger.error(f"Ошибка при выполнении скрипта: {e}")
            raise
    
    def commit(self) -> None:
        """
        Подтверждение транзакции.
        
        Сохраняет все изменения, внесенные в базу данных с момента последнего commit.
        """
        if not self.connection:
            logger.error("Нет соединения с базой данных")
            raise sqlite3.ProgrammingError("База данных не подключена")
        
        try:
            self.connection.commit()
            logger.info("Транзакция успешно подтверждена")
        except sqlite3.Error as e:
            logger.error(f"Ошибка при подтверждении транзакции: {e}")
            raise
    
    def rollback(self) -> None:
        """
        Откат транзакции.
        
        Отменяет все изменения, внесенные в базу данных с момента последнего commit.
        """
        if not self.connection:
            logger.warning("Нет соединения с базой данных для отката")
            return
        
        try:
            self.connection.rollback()
            logger.info("Транзакция успешно откачена")
        except sqlite3.Error as e:
            logger.error(f"Ошибка при откате транзакции: {e}")
    
    def fetchone(self, query: str, parameters: Optional[Tuple] = None) -> Optional[sqlite3.Row]:
        """
        Получение одной записи из результата запроса.
        
        Args:
            query: SQL запрос для выполнения
            parameters: Параметры для запроса (кортеж или None)
        
        Returns:
            sqlite3.Row или None: Одна запись или None, если записей нет
        """
        try:
            logger.info(f"Выполнение запроса fetchone: {query}")
            cursor = self.execute(query, parameters)
            result = cursor.fetchone()
            if result:
                logger.info(f"Найдена одна запись: {dict(result)}")
            else:
                logger.info("Записей не найдено")
            return result
        except sqlite3.Error as e:
            logger.error(f"Ошибка при получении одной записи: {e}")
            raise
    
    def fetchall(self, query: str, parameters: Optional[Tuple] = None) -> List[sqlite3.Row]:
        """
        Получение всех записей из результата запроса.
        
        Args:
            query: SQL запрос для выполнения
            parameters: Параметры для запроса (кортеж или None)
        
        Returns:
            List[sqlite3.Row]: Список всех записей
        """
        try:
            logger.info(f"Выполнение запроса fetchall: {query}")
            cursor = self.execute(query, parameters)
            results = cursor.fetchall()
            logger.info(f"Найдено записей: {len(results)}")
            return results
        except sqlite3.Error as e:
            logger.error(f"Ошибка при получении всех записей: {e}")
            raise
    
    def fetchmany(self, query: str, size: int = 1, parameters: Optional[Tuple] = None) -> List[sqlite3.Row]:
        """
        Получение указанного количества записей из результата запроса.
        
        Args:
            query: SQL запрос для выполнения
            size: Количество записей для получения
            parameters: Параметры для запроса (кортеж или None)
        
        Returns:
            List[sqlite3.Row]: Список записей (до указанного количества)
        """
        try:
            logger.info(f"Выполнение запроса fetchmany (size={size}): {query}")
            cursor = self.execute(query, parameters)
            results = cursor.fetchmany(size)
            logger.info(f"Найдено записей: {len(results)}")
            return results
        except sqlite3.Error as e:
            logger.error(f"Ошибка при получении нескольких записей: {e}")
            raise
    
    def insert(self, table: str, data: Dict[str, Any]) -> int:
        """
        Вставка одной записи в таблицу.
        
        Args:
            table: Название таблицы
            data: Словарь с данными для вставки (ключи - названия колонок)
        
        Returns:
            int: ID последней вставленной записи
        """
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
        parameters = tuple(data.values())
        
        try:
            logger.info(f"Вставка записи в таблицу {table}")
            logger.info(f"Данные: {data}")
            cursor = self.execute(query, parameters)
            self.commit()
            last_id = cursor.lastrowid
            logger.info(f"Запись успешно вставлена. ID: {last_id}")
            return last_id
        except sqlite3.Error as e:
            logger.error(f"Ошибка при вставке записи: {e}")
            self.rollback()
            raise
    
    def insert_many(self, table: str, data_list: List[Dict[str, Any]]) -> None:
        """
        Вставка множества записей в таблицу.
        
        Args:
            table: Название таблицы
            data_list: Список словарей с данными для вставки
        """
        if not data_list:
            logger.warning("Список данных для вставки пуст")
            return
        
        columns = ', '.join(data_list[0].keys())
        placeholders = ', '.join(['?' for _ in data_list[0]])
        query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
        parameters_list = [tuple(data.values()) for data in data_list]
        
        try:
            logger.info(f"Вставка {len(data_list)} записей в таблицу {table}")
            self.executemany(query, parameters_list)
            self.commit()
            logger.info(f"Успешно вставлено {len(data_list)} записей")
        except sqlite3.Error as e:
            logger.error(f"Ошибка при массовой вставке записей: {e}")
            self.rollback()
            raise
    
    def select(self, table: str, columns: str = "*", where: Optional[str] = None, 
               where_params: Optional[Tuple] = None, order_by: Optional[str] = None,
               limit: Optional[int] = None) -> List[sqlite3.Row]:
        """
        Выборка записей из таблицы.
        
        Args:
            table: Название таблицы
            columns: Список колонок для выборки (по умолчанию все)
            where: Условие WHERE (без ключевого слова WHERE)
            where_params: Параметры для условия WHERE
            order_by: Сортировка (ORDER BY clause без ключевого слова ORDER BY)
            limit: Ограничение количества записей
        
        Returns:
            List[sqlite3.Row]: Список найденных записей
        """
        query = f"SELECT {columns} FROM {table}"
        
        if where:
            query += f" WHERE {where}"
        
        if order_by:
            query += f" ORDER BY {order_by}"
        
        if limit:
            query += f" LIMIT {limit}"
        
        try:
            logger.info(f"Выборка записей из таблицы {table}")
            return self.fetchall(query, where_params)
        except sqlite3.Error as e:
            logger.error(f"Ошибка при выборке записей: {e}")
            raise
    
    def select_one(self, table: str, columns: str = "*", where: Optional[str] = None,
                   where_params: Optional[Tuple] = None, order_by: Optional[str] = None) -> Optional[sqlite3.Row]:
        """
        Выборка одной записи из таблицы.
        
        Args:
            table: Название таблицы
            columns: Список колонок для выборки (по умолчанию все)
            where: Условие WHERE (без ключевого слова WHERE)
            where_params: Параметры для условия WHERE
            order_by: Сортировка (ORDER BY clause без ключевого слова ORDER BY)
        
        Returns:
            sqlite3.Row или None: Найденная запись или None
        """
        query = f"SELECT {columns} FROM {table}"
        
        if where:
            query += f" WHERE {where}"
        
        if order_by:
            query += f" ORDER BY {order_by}"
        
        query += " LIMIT 1"
        
        try:
            logger.info(f"Выборка одной записи из таблицы {table}")
            return self.fetchone(query, where_params)
        except sqlite3.Error as e:
            logger.error(f"Ошибка при выборке одной записи: {e}")
            raise
    
    def update(self, table: str, data: Dict[str, Any], where: str, 
               where_params: Optional[Tuple] = None) -> int:
        """
        Обновление записей в таблице.
        
        Args:
            table: Название таблицы
            data: Словарь с данными для обновления (ключи - названия колонок)
            where: Условие WHERE (без ключевого слова WHERE)
            where_params: Параметры для условия WHERE
        
        Returns:
            int: Количество обновленных записей
        """
        set_clause = ', '.join([f"{key} = ?" for key in data.keys()])
        query = f"UPDATE {table} SET {set_clause} WHERE {where}"
        
        parameters = tuple(data.values())
        if where_params:
            parameters += where_params
        
        try:
            logger.info(f"Обновление записей в таблице {table}")
            logger.info(f"Данные для обновления: {data}")
            logger.info(f"Условие WHERE: {where}")
            cursor = self.execute(query, parameters)
            self.commit()
            affected_rows = cursor.rowcount
            logger.info(f"Обновлено записей: {affected_rows}")
            return affected_rows
        except sqlite3.Error as e:
            logger.error(f"Ошибка при обновлении записей: {e}")
            self.rollback()
            raise
    
    def delete(self, table: str, where: str, where_params: Optional[Tuple] = None) -> int:
        """
        Удаление записей из таблицы.
        
        Args:
            table: Название таблицы
            where: Условие WHERE (без ключевого слова WHERE)
            where_params: Параметры для условия WHERE
        
        Returns:
            int: Количество удаленных записей
        """
        query = f"DELETE FROM {table} WHERE {where}"
        
        try:
            logger.info(f"Удаление записей из таблицы {table}")
            logger.info(f"Условие WHERE: {where}")
            cursor = self.execute(query, where_params)
            self.commit()
            affected_rows = cursor.rowcount
            logger.info(f"Удалено записей: {affected_rows}")
            return affected_rows
        except sqlite3.Error as e:
            logger.error(f"Ошибка при удалении записей: {e}")
            self.rollback()
            raise
    
    def create_table(self, table_name: str, columns: Dict[str, str]) -> None:
        """
        Создание таблицы.
        
        Args:
            table_name: Название таблицы
            columns: Словарь с описанием колонок (ключ - название, значение - тип и ограничения)
                    Например: {'id': 'INTEGER PRIMARY KEY AUTOINCREMENT', 'name': 'TEXT NOT NULL'}
        """
        columns_def = ', '.join([f"{name} {definition}" for name, definition in columns.items()])
        query = f"CREATE TABLE IF NOT EXISTS {table_name} ({columns_def})"
        
        try:
            logger.info(f"Создание таблицы {table_name}")
            logger.info(f"Колонки: {columns}")
            self.execute(query)
            self.commit()
            logger.info(f"Таблица {table_name} успешно создана")
        except sqlite3.Error as e:
            logger.error(f"Ошибка при создании таблицы: {e}")
            self.rollback()
            raise
    
    def drop_table(self, table_name: str, if_exists: bool = True) -> None:
        """
        Удаление таблицы.
        
        Args:
            table_name: Название таблицы
            if_exists: Если True, ошибка не возникнет, если таблица не существует
        """
        if if_exists:
            query = f"DROP TABLE IF EXISTS {table_name}"
        else:
            query = f"DROP TABLE {table_name}"
        
        try:
            logger.info(f"Удаление таблицы {table_name}")
            self.execute(query)
            self.commit()
            logger.info(f"Таблица {table_name} успешно удалена")
        except sqlite3.Error as e:
            logger.error(f"Ошибка при удалении таблицы: {e}")
            self.rollback()
            raise
    
    def table_exists(self, table_name: str) -> bool:
        """
        Проверка существования таблицы.
        
        Args:
            table_name: Название таблицы
        
        Returns:
            bool: True, если таблица существует, False в противном случае
        """
        query = "SELECT name FROM sqlite_master WHERE type='table' AND name=?"
        
        try:
            logger.info(f"Проверка существования таблицы {table_name}")
            result = self.fetchone(query, (table_name,))
            exists = result is not None
            logger.info(f"Таблица {table_name} существует: {exists}")
            return exists
        except sqlite3.Error as e:
            logger.error(f"Ошибка при проверке существования таблицы: {e}")
            raise
    
    def get_table_info(self, table_name: str) -> List[sqlite3.Row]:
        """
        Получение информации о структуре таблицы.
        
        Args:
            table_name: Название таблицы
        
        Returns:
            List[sqlite3.Row]: Информация о колонках таблицы
        """
        query = f"PRAGMA table_info({table_name})"
        
        try:
            logger.info(f"Получение информации о таблице {table_name}")
            result = self.fetchall(query)
            logger.info(f"Найдено колонок: {len(result)}")
            return result
        except sqlite3.Error as e:
            logger.error(f"Ошибка при получении информации о таблице: {e}")
            raise
    
    def get_all_tables(self) -> List[str]:
        """
        Получение списка всех таблиц в базе данных.
        
        Returns:
            List[str]: Список названий таблиц
        """
        query = "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        
        try:
            logger.info("Получение списка всех таблиц")
            results = self.fetchall(query)
            tables = [row['name'] for row in results]
            logger.info(f"Найдено таблиц: {len(tables)}")
            return tables
        except sqlite3.Error as e:
            logger.error(f"Ошибка при получении списка таблиц: {e}")
            raise
    
    def count(self, table: str, where: Optional[str] = None, 
              where_params: Optional[Tuple] = None) -> int:
        """
        Подсчет количества записей в таблице.
        
        Args:
            table: Название таблицы
            where: Условие WHERE (без ключевого слова WHERE)
            where_params: Параметры для условия WHERE
        
        Returns:
            int: Количество записей
        """
        query = f"SELECT COUNT(*) as count FROM {table}"
        
        if where:
            query += f" WHERE {where}"
        
        try:
            logger.info(f"Подсчет записей в таблице {table}")
            result = self.fetchone(query, where_params)
            count = result['count'] if result else 0
            logger.info(f"Найдено записей: {count}")
            return count
        except sqlite3.Error as e:
            logger.error(f"Ошибка при подсчете записей: {e}")
            raise
    
    @contextmanager
    def transaction(self):
        """
        Контекстный менеджер для работы с транзакциями.
        
        При успешном выполнении блока транзакция автоматически подтверждается,
        при возникновении исключения - откатывается.
        
        Example:
            with db.transaction():
                db.insert('users', {'name': 'John'})
                db.update('users', {'age': 30}, 'id = ?', (1,))
        """
        try:
            logger.info("Начало транзакции")
            yield self
            self.commit()
            logger.info("Транзакция успешно завершена")
        except Exception as e:
            logger.error(f"Ошибка в транзакции, выполняется откат: {e}")
            self.rollback()
            raise
