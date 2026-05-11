import requests
import sqlite3

# Настройки
URL = 'https://agent-6a00798b2ddfc9f5624--glittery-blini-fc9ca1.netlify.app/api/leaderboard'
DB_NAME = 'leaderboard.db'

def create_database():
    """Создаёт таблицу в БД, если её нет"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leaderboard (
            rank INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            wins INTEGER NOT NULL,
            losses INTEGER NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def parse_leaderboard():
    """Парсит JSON‑данные таблицы лидеров и сохраняет в БД"""
    try:
        # Загрузка данных
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(URL, headers=headers)
        response.raise_for_status()

        # Парсинг JSON (вместо HTML)
        data = response.json()  # автоматически преобразует JSON в список словарей

        # Подключение к БД
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Очистка таблицы перед обновлением (опционально)
        cursor.execute('DELETE FROM leaderboard')

        # Сохранение данных в БД
        for index, player in enumerate(data, start=1):
            cursor.execute(
                'INSERT OR REPLACE INTO leaderboard (rank, name, wins, losses) VALUES (?, ?, ?, ?)',
                (index, player['username'], player['wins'], player['losses'])
            )

        conn.commit()
        conn.close()
        print(f"Успешно сохранено {len(data)} записей в {DB_NAME}")

    except requests.exceptions.RequestException as e:
        print(f"Ошибка загрузки данных: {e}")
    except ValueError as e:
        print(f"Ошибка парсинга JSON: {e}")
    except KeyError as e:
        print(f"Отсутствует поле в данных: {e}")
    except Exception as e:
        print(f"Произошла непредвиденная ошибка: {e}")

if __name__ == '__main__':
    create_database()
    parse_leaderboard()
