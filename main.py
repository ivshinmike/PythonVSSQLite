from database import Database
from typing import List, Optional

# Путь к базе данных
DB_PATH = "base.db"


class DatabaseManager:
    """
    Контекстный менеджер для работы с базой данных.
    Упрощает управление подключением к базе данных.
    """
    
    def __init__(self, db_path: str):
        """
        Инициализация менеджера базы данных.
        
        Args:
            db_path: Путь к файлу базы данных
        """
        self.db_path = db_path
        self.db: Optional[Database] = None
    
    def __enter__(self):
        """
        Вход в контекстный менеджер.
        Автоматически создает и подключает базу данных.
        
        Returns:
            Database: Экземпляр подключенной базы данных
        """
        self.db = Database(self.db_path)
        self.db.connect()
        return self.db
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Выход из контекстного менеджера.
        Автоматически отключается от базы данных.
        
        Args:
            exc_type: Тип исключения (если было)
            exc_val: Значение исключения (если было)
            exc_tb: Трассировка исключения (если было)
        """
        if self.db:
            self.db.disconnect()
        return False  # Пропускаем исключение дальше, если оно было


def search_movies_by_genre(genre: str, exact_match: bool = False) -> List[dict]:
    """
    Поиск фильмов по жанру в базе данных.
    
    Args:
        genre: Название жанра для поиска (регистр не учитывается)
        exact_match: Если True, ищет точное совпадение жанра.
                    Если False, ищет фильмы, где жанр содержит указанное значение
                    (учитывая, что жанры могут быть разделены символом " | ")
    
    Returns:
        List[dict]: Список найденных фильмов с информацией:
                   - rank: Рейтинг фильма
                   - title: Название фильма
                   - year: Год выхода
                   - genre: Жанры фильма
                   - director: Режиссер
                   - imdb_rating: Рейтинг IMDB
                   - duration_original: Длительность
    """
    # Использование контекстного менеджера DatabaseManager
    with DatabaseManager(DB_PATH) as db:
        if exact_match:
            # Точное совпадение (ищет фильмы, где жанр точно равен указанному)
            query = """
                SELECT rank, title, year, genre, director, imdb_rating, duration_original
                FROM movies
                WHERE LOWER(genre) = LOWER(?)
                ORDER BY imdb_rating DESC, rank ASC
            """
            params = (genre,)
        else:
            # Поиск по частичному совпадению
            # Учитываем, что жанры могут быть разделены символом " | "
            # Ищем жанр, который может быть:
            # - точным совпадением
            # - в начале списка (например, "Drama | Crime")
            # - в середине списка (например, "Action | Drama | Thriller")
            # - в конце списка (например, "Crime | Drama")
            # Формируем паттерны поиска в Python
            genre_lower = genre.lower()
            pattern_exact = genre_lower
            pattern_start = f"{genre_lower} |%"
            pattern_middle = f"%| {genre_lower} |%"
            pattern_end = f"%| {genre_lower}"
            
            query = """
                SELECT rank, title, year, genre, director, imdb_rating, duration_original
                FROM movies
                WHERE LOWER(genre) = ?
                   OR LOWER(genre) LIKE ?
                   OR LOWER(genre) LIKE ?
                   OR LOWER(genre) LIKE ?
                ORDER BY imdb_rating DESC, rank ASC
            """
            params = (pattern_exact, pattern_start, pattern_middle, pattern_end)
        
        # Выполнение запроса
        results = db.fetchall(query, params)
        
        # Преобразование результатов в список словарей для удобства
        movies = []
        for row in results:
            movies.append({
                'rank': row['rank'],
                'title': row['title'],
                'year': row['year'],
                'genre': row['genre'],
                'director': row['director'],
                'imdb_rating': row['imdb_rating'],
                'duration_original': row['duration_original']
            })
        
        return movies


def search_movies_by_title(title_word: str) -> List[dict]:
    """
    Поиск фильмов по слову в названии.
    
    Args:
        title_word: Слово для поиска в названии фильма (регистр не учитывается)
    
    Returns:
        List[dict]: Список найденных фильмов с информацией:
                   - rank: Рейтинг фильма
                   - title: Название фильма
                   - year: Год выхода
                   - genre: Жанры фильма
                   - director: Режиссер
                   - imdb_rating: Рейтинг IMDB
                   - duration_original: Длительность
    """
    with DatabaseManager(DB_PATH) as db:
        query = """
            SELECT rank, title, year, genre, director, imdb_rating, duration_original
            FROM movies
            WHERE LOWER(title) LIKE LOWER(?)
            ORDER BY imdb_rating DESC, rank ASC
        """
        # Используем LIKE с символами % для поиска слова в любой части названия
        params = (f'%{title_word}%',)
        
        # Выполнение запроса
        results = db.fetchall(query, params)
        
        # Преобразование результатов в список словарей для удобства
        movies = []
        for row in results:
            movies.append({
                'rank': row['rank'],
                'title': row['title'],
                'year': row['year'],
                'genre': row['genre'],
                'director': row['director'],
                'imdb_rating': row['imdb_rating'],
                'duration_original': row['duration_original']
            })
        
        return movies


def get_top_movies_after_year(year: int = 2015, limit: int = 10) -> List[dict]:
    """
    Получает топ фильмов после указанного года, отсортированных по рейтингу IMDB.
    
    Args:
        year: Год, после которого искать фильмы (по умолчанию 2015)
        limit: Количество фильмов для возврата (по умолчанию 10)
    
    Returns:
        List[dict]: Список фильмов с информацией:
                   - rank: Рейтинг фильма
                   - title: Название фильма
                   - year: Год выхода
                   - genre: Жанры фильма
                   - director: Режиссер
                   - imdb_rating: Рейтинг IMDB
                   - duration_original: Длительность
    """
    with DatabaseManager(DB_PATH) as db:
        query = """
            SELECT rank, title, year, genre, director, imdb_rating, duration_original
            FROM movies
            WHERE year > ?
               AND year IS NOT NULL
               AND imdb_rating IS NOT NULL
            ORDER BY imdb_rating DESC, rank ASC
            LIMIT ?
        """
        params = (year, limit)
        
        # Выполнение запроса
        results = db.fetchall(query, params)
        
        # Преобразование результатов в список словарей для удобства
        movies = []
        for row in results:
            movies.append({
                'rank': row['rank'],
                'title': row['title'],
                'year': row['year'],
                'genre': row['genre'],
                'director': row['director'],
                'imdb_rating': row['imdb_rating'],
                'duration_original': row['duration_original']
            })
        
        return movies


def display_movies(movies: List[dict]):
    """
    Выводит информацию о найденных фильмах в удобочитаемом формате.
    
    Args:
        movies: Список фильмов для отображения
    """
    if not movies:
        print("Фильмы не найдены.")
        return
    
    print(f"\nНайдено фильмов: {len(movies)}")
    print("=" * 100)
    
    for movie in movies:
        print(f"\n#{movie['rank']} | {movie['title']} ({movie['year']})")
        print(f"   Жанр: {movie['genre']}")
        print(f"   Режиссер: {movie['director']}")
        print(f"   Рейтинг IMDB: {movie['imdb_rating']} ⭐")
        print(f"   Длительность: {movie['duration_original']}")
        print("-" * 100)


def parse_duration(duration_str: str) -> Optional[int]:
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


def insert_movie():
    """
    Функция для добавления нового фильма в базу данных через интерактивный ввод.
    
    Запрашивает у пользователя данные о фильме через input() и вставляет их в базу данных.
    """
    print("=" * 100)
    print("Добавление нового фильма в базу данных")
    print("=" * 100)
    
    # Запрашиваем обязательные поля
    print("\nВведите данные о фильме (поля с * обязательны):")
    
    # Рейтинг (обязательное поле)
    while True:
        rank_input = input("\n* Рейтинг (позиция в рейтинге): ").strip()
        if rank_input:
            try:
                rank = int(rank_input)
                break
            except ValueError:
                print("Ошибка: Введите целое число")
        else:
            print("Ошибка: Поле обязательно для заполнения")
    
    # Название (обязательное поле)
    while True:
        title = input("* Название фильма: ").strip()
        if title:
            break
        else:
            print("Ошибка: Поле обязательно для заполнения")
    
    # Год (опциональное)
    year_input = input("Год выпуска (опционально): ").strip()
    year = None
    if year_input:
        try:
            year = int(year_input)
        except ValueError:
            print("Предупреждение: Некорректный формат года, поле будет пропущено")
    
    # Жанр (опциональное)
    genre = input("Жанр (опционально, несколько жанров через ' | '): ").strip() or None
    
    # Длительность (опциональное)
    duration_original = input("Длительность в формате '2h 22min' (опционально): ").strip() or None
    duration_minutes = parse_duration(duration_original) if duration_original else None
    
    # Страна происхождения (опциональное)
    origin = input("Страна происхождения (опционально): ").strip() or None
    
    # Режиссер (опциональное)
    director = input("Режиссер (опционально): ").strip() or None
    
    # Рейтинг IMDB (опциональное)
    imdb_rating_input = input("Рейтинг IMDB (опционально, например 8.5): ").strip()
    imdb_rating = None
    if imdb_rating_input:
        try:
            imdb_rating = float(imdb_rating_input)
        except ValueError:
            print("Предупреждение: Некорректный формат рейтинга, поле будет пропущено")
    
    # Количество оценок (опциональное)
    rating_count_input = input("Количество оценок (опционально): ").strip()
    rating_count = None
    if rating_count_input:
        try:
            rating_count = int(rating_count_input)
        except ValueError:
            print("Предупреждение: Некорректный формат количества оценок, поле будет пропущено")
    
    # Ссылка на IMDB (опциональное)
    imdb_link = input("Ссылка на IMDB (опционально): ").strip() or None
    
    # Формируем словарь с данными для вставки
    movie_data = {
        "rank": rank,
        "title": title,
        "year": year,
        "genre": genre,
        "duration_original": duration_original,
        "origin": origin,
        "director": director,
        "imdb_rating": imdb_rating,
        "rating_count": rating_count,
        "imdb_link": imdb_link
    }
    
    # Добавляем duration_minutes только если удалось распарсить
    if duration_minutes is not None:
        movie_data["duration_minutes"] = duration_minutes
    
    # Удаляем None значения, чтобы использовать значения по умолчанию в БД
    movie_data = {k: v for k, v in movie_data.items() if v is not None}
    
    # Вставляем данные в базу данных
    try:
        with DatabaseManager(DB_PATH) as db:
            movie_id = db.insert("movies", movie_data)
            print(f"\n✓ Фильм успешно добавлен в базу данных! ID: {movie_id}")
            print(f"  Название: {title}")
            print(f"  Рейтинг: {rank}")
            if year:
                print(f"  Год: {year}")
            if director:
                print(f"  Режиссер: {director}")
    except Exception as e:
        print(f"\n✗ Ошибка при добавлении фильма: {e}")
        return
    
    print("=" * 100)


def main():
    """
    Основная функция для демонстрации поиска фильмов по жанру.
    """
    print("=" * 100)
    print("Поиск фильмов по жанру")
    print("=" * 100)
    
    # Пример 1: Поиск драматических фильмов
    print("\n[Пример 1] Поиск фильмов жанра 'Drama' (частичное совпадение):")
    drama_movies = search_movies_by_genre("Drama", exact_match=False)
    print(f"Найдено драматических фильмов: {len(drama_movies)}")
    if drama_movies:
        print("\nПервые 5 результатов:")
        display_movies(drama_movies[:5])
    
    # Пример 2: Поиск криминальных фильмов
    print("\n\n[Пример 2] Поиск фильмов жанра 'Crime':")
    crime_movies = search_movies_by_genre("Crime", exact_match=False)
    print(f"Найдено криминальных фильмов: {len(crime_movies)}")
    if crime_movies:
        print("\nПервые 5 результатов:")
        display_movies(crime_movies[:5])
    
    # Пример 3: Поиск комедийных фильмов
    print("\n\n[Пример 3] Поиск фильмов жанра 'Comedy':")
    comedy_movies = search_movies_by_genre("Comedy", exact_match=False)
    print(f"Найдено комедийных фильмов: {len(comedy_movies)}")
    if comedy_movies:
        display_movies(comedy_movies)
    
    # Пример 4: Поиск научно-фантастических фильмов
    print("\n\n[Пример 4] Поиск фильмов жанра 'Sci-Fi':")
    scifi_movies = search_movies_by_genre("Sci-Fi", exact_match=False)
    if not scifi_movies:
        scifi_movies = search_movies_by_genre("Science Fiction", exact_match=False)
    print(f"Найдено научно-фантастических фильмов: {len(scifi_movies)}")
    if scifi_movies:
        display_movies(scifi_movies)
    
    # Пример 5: Интерактивный поиск
    print("\n\n[Пример 5] Интерактивный поиск")
    print("Для выхода введите 'quit' или 'exit'")
    
    while True:
        print("\n" + "=" * 100)
        print("Меню поиска:")
        print("1. Поиск по жанру")
        print("2. Поиск по слову в названии")
        print("Для выхода введите 'quit', 'exit' или 'q'")
        print("=" * 100)
        
        choice = input("\nВыберите пункт меню (1 или 2): ").strip()
        
        if choice.lower() in ['quit', 'exit', 'выход', 'q']:
            print("Завершение работы...")
            break
        
        if choice == '1':
            # Поиск по жанру
            genre_input = input("\nВведите жанр для поиска: ").strip()
            
            if not genre_input:
                print("Пожалуйста, введите название жанра.")
                continue
            
            found_movies = search_movies_by_genre(genre_input, exact_match=False)
            display_movies(found_movies)
        
        elif choice == '2':
            # Поиск по названию
            title_input = input("\nВведите слово для поиска в названии фильма: ").strip()
            
            if not title_input:
                print("Пожалуйста, введите слово для поиска.")
                continue
            
            found_movies = search_movies_by_title(title_input)
            display_movies(found_movies)
        
        else:
            print("Неверный выбор. Пожалуйста, выберите 1 или 2.")
            continue




if __name__ == "__main__":
    main()
