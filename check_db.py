import sqlite3

def check_database():
    """Проверяет содержимое базы данных"""
    try:
        conn = sqlite3.connect('leaderboard.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM leaderboard ORDER BY rank")
        rows = cursor.fetchall()


        if not rows:
            print("Таблица лидеров пуста.")
            return

        print("Таблица лидеров:")
        print("-" * 60)  # Исправлено: закрывающая кавычка добавлена
        for row in rows:
            rank = row[0]
            name = row[1]
            wins = row[2]
            losses = row[3]
            win_rate = (wins / (wins + losses) * 100) if (wins + losses) > 0 else 0
            print(f"{rank:2}. {name:<15} — побед: {wins:2}, поражений: {losses:2} (win rate: {win_rate:.1f}%)")

        print(f"\nВсего записей: {len(rows)}")
        conn.close()

    except sqlite3.Error as e:
        print(f"Ошибка работы с базой данных: {e}")
    except Exception as e:
        print(f"Произошла непредвиденная ошибка: {e}")

if __name__ == '__main__':
    check_database()
