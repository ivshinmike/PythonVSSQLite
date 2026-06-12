"""
Скрипт для получения топ-10 фильмов после 2015 года по рейтингу IMDB.

Использование:
    python top_movies_after_2015.py
"""

from main import get_top_movies_after_year, display_movies

def main():
    """
    Основная функция для демонстрации получения топ-10 фильмов после 2015 года.
    """
    print("=" * 100)
    print("Топ-10 фильмов после 2015 года по рейтингу IMDB")
    print("=" * 100)
    
    # Получаем топ-10 фильмов после 2015 года
    top_movies = get_top_movies_after_year(year=2015, limit=10)
    
    if top_movies:
        print(f"\nНайдено фильмов: {len(top_movies)}")
        display_movies(top_movies)
    else:
        print("\nФильмы после 2015 года не найдены.")
    
    print("\n" + "=" * 100)
    print("Завершено!")
    print("=" * 100)


if __name__ == "__main__":
    main()