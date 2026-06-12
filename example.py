import database
from database import Database

# Путь к базе данных
DB_PATH = "base.db"


def main():
    """
    Пример использования модуля для работы с SQLite3.
    """
    print("=" * 60)
    print("Пример работы с базой данных SQLite3")
    print("=" * 60)
    
    # Пример 1: Использование контекстного менеджера (рекомендуемый способ)
    print("\n[1] Создание таблицы и вставка данных через контекстный менеджер")
    with Database(DB_PATH) as db:
        # Создание таблицы пользователей
        db.create_table(
            "users",
            {
                "id": "INTEGER PRIMARY KEY AUTOINCREMENT",
                "name": "TEXT NOT NULL",
                "email": "TEXT UNIQUE NOT NULL",
                "age": "INTEGER",
                "created_at": "TEXT DEFAULT CURRENT_TIMESTAMP"
            }
        )
        
        # Вставка одной записи
        user_id = db.insert("users", {
            "name": "Иван Иванов",
            "email": "ivan@example.com",
            "age": 25
        })
        print(f"Создан пользователь с ID: {user_id}")
        
        # Вставка нескольких записей
        db.insert_many("users", [
            {"name": "Петр Петров", "email": "petr@example.com", "age": 30},
            {"name": "Мария Сидорова", "email": "maria@example.com", "age": 28},
            {"name": "Анна Козлова", "email": "anna@example.com", "age": 32}
        ])
        print("Добавлено еще 3 пользователя")
    
    # Пример 2: Подключение и отключение вручную
    print("\n[2] Чтение данных из базы")
    db = Database(DB_PATH)
    db.connect()
    
    try:
        # Получение всех пользователей
        all_users = db.select("users")
        print(f"\nВсего пользователей в базе: {len(all_users)}")
        for user in all_users:
            print(f"  - ID: {user['id']}, Имя: {user['name']}, Email: {user['email']}, Возраст: {user['age']}")
        
        # Получение одного пользователя
        user = db.select_one("users", where="email = ?", where_params=("ivan@example.com",))
        if user:
            print(f"\nНайден пользователь: {user['name']} ({user['email']})")
        
        # Получение пользователей с условием
        young_users = db.select("users", where="age < ?", where_params=(30,), order_by="age ASC")
        print(f"\nПользователи младше 30 лет: {len(young_users)}")
        for user in young_users:
            print(f"  - {user['name']}, возраст: {user['age']}")
        
        # Подсчет записей
        count = db.count("users")
        print(f"\nОбщее количество пользователей: {count}")
        
        # Использование fetchall напрямую
        users_with_anna = db.fetchall("SELECT * FROM users WHERE name LIKE ?", ("%Анна%",))
        print(f"\nПользователи с именем, содержащим 'Анна': {len(users_with_anna)}")
        for user in users_with_anna:
            print(f"  - {user['name']}")
            
    finally:
        db.disconnect()
    
    # Пример 3: Обновление данных
    print("\n[3] Обновление данных")
    with Database(DB_PATH) as db:
        # Обновление возраста пользователя
        updated = db.update("users", {"age": 26}, "email = ?", ("ivan@example.com",))
        print(f"Обновлено записей: {updated}")
        
        # Проверка обновления
        user = db.select_one("users", where="email = ?", where_params=("ivan@example.com",))
        if user:
            print(f"Обновленный возраст пользователя {user['name']}: {user['age']}")
    
    # Пример 4: Удаление данных
    print("\n[4] Удаление данных")
    with Database(DB_PATH) as db:
        # Удаление пользователя по email
        deleted = db.delete("users", "email = ?", ("anna@example.com",))
        print(f"Удалено записей: {deleted}")
        
        # Проверка удаления
        count_after_delete = db.count("users")
        print(f"Осталось пользователей: {count_after_delete}")
    
    # Пример 5: Работа с транзакциями
    print("\n[5] Работа с транзакциями")
    with Database(DB_PATH) as db:
        try:
            # Начало транзакции
            with db.transaction():
                db.insert("users", {"name": "Тестовый Пользователь", "email": "test1@example.com", "age": 20})
                db.insert("users", {"name": "Тестовый Пользователь 2", "email": "test2@example.com", "age": 21})
                db.insert("users", {"name": "Тестовый Пользователь 3", "email": "test3@example.com", "age": 22})
                print("В транзакции добавлено 3 пользователя")
                # Транзакция автоматически зафиксируется при успешном завершении
        except Exception as e:
            print(f"Ошибка в транзакции (будет откат): {e}")
        
        # Проверка результатов транзакции
        count_after_transaction = db.count("users")
        print(f"Пользователей после транзакции: {count_after_transaction}")
    
    # Пример 6: Информация о базе данных
    print("\n[6] Информация о базе данных")
    with Database(DB_PATH) as db:
        # Получение списка всех таблиц
        tables = db.get_all_tables()
        print(f"Таблицы в базе данных: {tables}")
        
        # Проверка существования таблицы
        exists = db.table_exists("users")
        print(f"Таблица 'users' существует: {exists}")
        
        # Информация о структуре таблицы
        if exists:
            table_info = db.get_table_info("users")
            print("\nСтруктура таблицы 'users':")
            for column in table_info:
                print(f"  - {column['name']}: {column['type']} (NULL: {not column['notnull']})")
    
    # Пример 7: Выполнение произвольных SQL запросов
    print("\n[7] Выполнение произвольных SQL запросов")
    with Database(DB_PATH) as db:
        # Использование execute для сложных запросов
        result = db.fetchall(
            "SELECT name, age, email FROM users WHERE age BETWEEN ? AND ? ORDER BY age DESC",
            (25, 35)
        )
        print("Пользователи в возрасте от 25 до 35 лет (по убыванию возраста):")
        for row in result:
            print(f"  - {row['name']}, {row['age']} лет, {row['email']}")
        
        # Использование fetchmany для получения ограниченного количества записей
        first_two = db.fetchmany("SELECT * FROM users ORDER BY id ASC", size=2)
        print(f"\nПервые 2 пользователя:")
        for user in first_two:
            print(f"  - {user['name']} (ID: {user['id']})")
    
    # Пример 8: Работа с несколькими таблицами
    print("\n[8] Создание связанных таблиц")
    with Database(DB_PATH) as db:
        # Создание таблицы заказов с внешним ключом
        # Используем executescript для более сложной структуры с FOREIGN KEY
        db.executescript("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                product TEXT NOT NULL,
                quantity INTEGER DEFAULT 1,
                price REAL NOT NULL,
                order_date TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            );
        """)
        db.commit()
        
        # Получение первого пользователя для создания заказа
        first_user = db.select_one("users", order_by="id ASC")
        if first_user:
            # Вставка заказа
            order_id = db.insert("orders", {
                "user_id": first_user['id'],
                "product": "Ноутбук",
                "quantity": 1,
                "price": 50000.00
            })
            print(f"Создан заказ с ID: {order_id} для пользователя {first_user['name']}")
            
            # Запрос с JOIN
            orders_with_users = db.fetchall("""
                SELECT u.name, u.email, o.product, o.quantity, o.price, o.order_date
                FROM orders o
                JOIN users u ON o.user_id = u.id
            """)
            print(f"\nЗаказы с информацией о пользователях:")
            for order in orders_with_users:
                print(f"  - {order['name']} ({order['email']}): {order['product']} x{order['quantity']} = {order['price']} руб.")
    
    # Пример 9: Использование executescript для выполнения нескольких команд
    print("\n[9] Выполнение SQL скрипта")
    with Database(DB_PATH) as db:
        # Создание таблицы и вставка тестовых данных через скрипт
        db.executescript("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT,
                price REAL
            );
            
            INSERT INTO products (name, category, price) VALUES
            ('Телефон', 'Электроника', 30000.00),
            ('Наушники', 'Электроника', 5000.00),
            ('Книга', 'Литература', 500.00);
        """)
        db.commit()
        print("Таблица products создана и заполнена данными")
        
        products = db.select("products")
        print(f"\nТовары в базе ({len(products)}):")
        for product in products:
            print(f"  - {product['name']} ({product['category']}): {product['price']} руб.")
    
    # Пример 10: Удаление таблицы
    print("\n[10] Удаление таблицы")
    with Database(DB_PATH) as db:
        if db.table_exists("products"):
            db.drop_table("products", if_exists=True)
            print("Таблица 'products' удалена")
    
    print("\n" + "=" * 60)
    print("Примеры использования завершены!")
    print("=" * 60)
    print(f"\nБаза данных сохранена в файле: {DB_PATH}")


if __name__ == "__main__":
    main()
