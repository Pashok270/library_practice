import os
import django
import sqlite3
import json

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from library.models import Book, BookSelection


def main():
    # Задание 1. Книги Карамзина
    result1 = list(Book.objects.filter(
        author="Карамзин"
    ).values("id", "title"))

    print("Задание 1:", result1)

    # Задание 2. Пять самых ранних книг
    result2 = list(Book.objects.order_by(
        "publication_year", "id"
    ).values()[:5])

    print("Задание 2:", result2)

    # Задание 3. Наличие романов
    result3 = list(Book.objects.filter(
        genre="роман"
    ).values("id", "title", "bookcopy__available_copies"))

    print("Задание 3:", result3)

    # Задание 4. Книги с 1850 года
    result4 = Book.objects.filter(
        publication_year__gte=1850
    ).count()

    print("Задание 4:", result4)

    # Задание 5. Рекомендуемые книги
    selected_ids = [7, 8, 13]

    for book_id in selected_ids:
        BookSelection.objects.get_or_create(
            book_id=book_id
        )

    result5 = list(BookSelection.objects.order_by(
        "book_id"
    ).values_list("book_id", flat=True))

    print("Задание 5:", result5)

    # Сохранение результатов в SQLite
    results = [result1, result2, result3, result4, result5]

    connection = sqlite3.connect("results.sqlite3")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS results (
            task_no INTEGER PRIMARY KEY,
            result_json TEXT NOT NULL
        )
    """)

    for task_no, result in enumerate(results, start=1):
        cursor.execute("""
            INSERT INTO results (task_no, result_json)
            VALUES (?, ?)
            ON CONFLICT(task_no) DO UPDATE SET
            result_json = excluded.result_json
        """, (
            task_no,
            json.dumps(result, ensure_ascii=False)
        ))

    connection.commit()
    connection.close()

    # Повторное открытие SQLite
    connection = sqlite3.connect("results.sqlite3")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT task_no, result_json
        FROM results
        ORDER BY task_no
    """)

    print("\nСохранённые результаты SQLite:")

    for task_no, result_json in cursor.fetchall():
        print(task_no, json.loads(result_json))

    connection.close()


if __name__ == "__main__":
    main()