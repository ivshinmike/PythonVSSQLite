import csv
import database
from database import Database

# Путь к CSV файлу и базе данных
CSV_FILE = "imdb_top_250.csv"
DB_PATH = "base.db"


def parse_duration(duration_str: str) -> int:
    """
    Преобразует строку длительности (например, "2h 22min") в минуты.
    
    Args:
        duration_str: Строка с длительностью фильма
    
    Returns:
        int: Длительность в минутах или None, если не удалось распарсить
    """
    if not duration_str or duration_str.strip() == "":
        return None
    
    try:
        hours = 0
        minutes = 0
        
        # Разделяем на часы и минуты
        parts = duration_str.replace("h", " ").replace("min", "").split()
        
        for i, part in enumerate(parts):
            if "h" in duration_str and i == 0:
                hours = int(part)
            elif "min" in duration_str or i == len(parts) - 1:
                minutes = int(part)
        
        return hours * 60 + minutes
    except (ValueError, IndexError):
        return None


def parse_rating_count(rating_str: str) -> int:
    """
    Преобразует строку с количеством оценок в число.
    
    Args:
        rating_str: Строка с количеством оценок
    
    Returns:
        int: Количество оценок или None, если не удалось распарсить
    """
    if not rating_str or rating_str.strip() == "":
        return None
    
    try:
        # Убираем пробелы и преобразуем в число
        return int(rating_str.replace(",", "").replace(" ", ""))
    except ValueError:
        return None


def load_csv_to_database():
    """
    Загружает данные из CSV файла в базу данных SQLite.
    """
    print("=" * 60)
    print("Загрузка данных из CSV в базу данных")
    print("=" * 60)
    
    # Подключение к базе данных через контекстный менеджер
    with Database(DB_PATH) as db:
        # Создание таблицы для фильмов
        print("\n[1] Создание таблицы movies...")
        db.create_table(
            "movies",
            {
                "id": "INTEGER PRIMARY KEY AUTOINCREMENT",
                "rank": "INTEGER NOT NULL",
                "title": "TEXT NOT NULL",
                "year": "INTEGER",
                "genre": "TEXT",
                "duration_minutes": "INTEGER",
                "duration_original": "TEXT",
                "origin": "TEXT",
                "director": "TEXT",
                "imdb_rating": "REAL",
                "rating_count": "INTEGER",
                "imdb_link": "TEXT"
            }
        )
        print("Таблица 'movies' успешно создана")
        
        # Проверка, есть ли уже данные в таблице
        existing_count = db.count("movies")
        if existing_count > 0:
            print(f"\nВ таблице уже есть {existing_count} записей.")
            response = input("Удалить существующие данные и загрузить заново? (y/n): ")
            if response.lower() == 'y':
                db.delete("movies", "1=1")  # Удаляем все записи
                print("Существующие данные удалены")
            else:
                print("Загрузка отменена")
                return
        
        # Чтение CSV файла и вставка данных
        print(f"\n[2] Чтение CSV файла: {CSV_FILE}")
        movies_data = []
        
        try:
            with open(CSV_FILE, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                
                for row_num, row in enumerate(reader, start=2):  # Начинаем с 2, т.к. первая строка - заголовок
                    try:
                        # Парсинг данных из CSV
                        # Первая колонка (индекс) доступна через пустой ключ ''
                        rank_str = row.get('', '').strip()
                        if rank_str:
                            rank = int(rank_str)
                        else:
                            rank = row_num - 1  # Используем номер строки, если индекс не указан
                        title = row.get('Title', '').strip()
                        year = int(row.get('Year', 0)) if row.get('Year', '').strip() else None
                        genre = row.get('Genre', '').strip()
                        duration_original = row.get('Duration', '').strip()
                        duration_minutes = parse_duration(duration_original)
                        origin = row.get('Origin', '').strip()
                        director = row.get('Director', '').strip()
                        imdb_rating = float(row.get('IMDB rating', 0)) if row.get('IMDB rating', '').strip() else None
                        rating_count = parse_rating_count(row.get('Rating count', ''))
                        imdb_link = row.get('IMDB link', '').strip()
                        
                        # Добавляем данные в список
                        movies_data.append({
                            "rank": rank,
                            "title": title,
                            "year": year,
                            "genre": genre,
                            "duration_minutes": duration_minutes,
                            "duration_original": duration_original,
                            "origin": origin,
                            "director": director,
                            "imdb_rating": imdb_rating,
                            "rating_count": rating_count,
                            "imdb_link": imdb_link
                        })
                        
                    except (ValueError, KeyError) as e:
                        print(f"Ошибка при обработке строки {row_num}: {e}")
                        print(f"Данные строки: {row}")
                        continue
            
            print(f"Прочитано {len(movies_data)} фильмов из CSV файла")
            
            # Вставка данных в базу данных
            print(f"\n[3] Вставка данных в базу данных...")
            if movies_data:
                # Используем insert_many для эффективной вставки
                db.insert_many("movies", movies_data)
                print(f"Успешно загружено {len(movies_data)} фильмов в базу данных")
            else:
                print("Нет данных для вставки")
                
        except FileNotFoundError:
            print(f"Ошибка: Файл {CSV_FILE} не найден!")
            return
        except Exception as e:
            print(f"Ошибка при чтении CSV файла: {e}")
            return
        
        # Вывод статистики
        print("\n[4] Статистика по загруженным данным:")
        total_count = db.count("movies")
        print(f"Всего фильмов в базе: {total_count}")
        
        # Топ-5 фильмов по рейтингу
        top_movies = db.select(
            "movies",
            columns="rank, title, year, imdb_rating",
            order_by="imdb_rating DESC",
            limit=5
        )
        print("\nТоп-5 фильмов по рейтингу IMDB:")
        for movie in top_movies:
            print(f"  {movie['rank']}. {movie['title']} ({movie['year']}) - {movie['imdb_rating']}")
        
        # Статистика по годам
        year_stats = db.fetchall("""
            SELECT year, COUNT(*) as count 
            FROM movies 
            WHERE year IS NOT NULL 
            GROUP BY year 
            ORDER BY count DESC 
            LIMIT 5
        """)
        print("\nТоп-5 годов по количеству фильмов:")
        for stat in year_stats:
            print(f"  {stat['year']}: {stat['count']} фильмов")
        
        # Статистика по режиссерам
        director_stats = db.fetchall("""
            SELECT director, COUNT(*) as count 
            FROM movies 
            WHERE director IS NOT NULL AND director != ''
            GROUP BY director 
            ORDER BY count DESC 
            LIMIT 5
        """)
        print("\nТоп-5 режиссеров по количеству фильмов:")
        for stat in director_stats:
            print(f"  {stat['director']}: {stat['count']} фильмов")
    
    print("\n" + "=" * 60)
    print(f"Загрузка завершена! База данных сохранена в: {DB_PATH}")
    print("=" * 60)


if __name__ == "__main__":
    load_csv_to_database()
