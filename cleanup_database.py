"""
Скрипт для очистки базы данных фильмов.

Удаляет фильмы старше 2005 года и оптимизирует базу данных командой VACUUM.

Использование:
    python cleanup_database.py
"""

from main import DatabaseManager, DB_PATH


def cleanup_old_movies(year_threshold: int = 2005):
    """
    Удаляет фильмы старше указанного года из базы данных.
    
    Args:
        year_threshold: Год, фильмы старше которого будут удалены (по умолчанию 2005)
    
    Returns:
        int: Количество удаленных фильмов
    """
    print("=" * 100)
    print("Очистка базы данных от старых фильмов")
    print("=" * 100)
    
    with DatabaseManager(DB_PATH) as db:
        # Сначала подсчитаем количество фильмов, которые будут удалены
        count_query = "SELECT COUNT(*) as count FROM movies WHERE year < ?"
        result = db.fetchone(count_query, (year_threshold,))
        movies_to_delete = result['count'] if result else 0
        
        if movies_to_delete == 0:
            print(f"\nФильмы старше {year_threshold} года не найдены.")
            return 0
        
        print(f"\nНайдено фильмов старше {year_threshold} года: {movies_to_delete}")
        
        # Показываем примеры фильмов, которые будут удалены
        preview_query = """
            SELECT rank, title, year 
            FROM movies 
            WHERE year < ? 
            ORDER BY year DESC 
            LIMIT 5
        """
        preview_movies = db.fetchall(preview_query, (year_threshold,))
        
        print("\nПримеры фильмов, которые будут удалены:")
        for movie in preview_movies:
            print(f"  - {movie['title']} ({movie['year']})")
        
        # Подтверждение от пользователя
        confirm = input(f"\nВы уверены, что хотите удалить {movies_to_delete} фильм(ов)? (yes/no): ").strip().lower()
        
        if confirm not in ['yes', 'y', 'да', 'д']:
            print("Операция отменена.")
            return 0
        
        # Удаляем фильмы старше указанного года
        print(f"\nУдаление фильмов старше {year_threshold} года...")
        deleted_count = db.delete("movies", "year < ?", (year_threshold,))
        
        print(f"✓ Успешно удалено фильмов: {deleted_count}")
        return deleted_count


def vacuum_database():
    """
    Оптимизирует базу данных командой VACUUM.
    
    VACUUM пересоздает файл базы данных, освобождая неиспользуемое пространство
    и оптимизируя структуру данных.
    """
    print("\n" + "=" * 100)
    print("Оптимизация базы данных (VACUUM)")
    print("=" * 100)
    
    with DatabaseManager(DB_PATH) as db:
        try:
            print("\nВыполнение команды VACUUM...")
            # VACUUM не поддерживает параметры и должен выполняться без них
            db.execute("VACUUM")
            db.commit()
            print("✓ База данных успешно оптимизирована!")
        except Exception as e:
            print(f"✗ Ошибка при выполнении VACUUM: {e}")
            raise


def main():
    """
    Основная функция скрипта очистки базы данных.
    """
    try:
        # Удаляем фильмы старше 2005 года
        deleted_count = cleanup_old_movies(year_threshold=2005)
        
        if deleted_count > 0:
            # Оптимизируем базу данных только если были удалены фильмы
            vacuum_database()
        
        print("\n" + "=" * 100)
        print("Очистка базы данных завершена!")
        print("=" * 100)
        
    except Exception as e:
        print(f"\n✗ Произошла ошибка: {e}")
        raise


if __name__ == "__main__":
    main()