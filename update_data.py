import requests
import sqlite3
import os

def update_leaderboard():
    try:
        # Получаем абсолютный путь к БД
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        DB_PATH = os.path.join(BASE_DIR, 'leaderboard.db')

        # Запрашиваем данные из API
        response = requests.get('https://agent-6a00798b2ddfc9f5624--glittery-blini-fc9ca1.netlify.app/api/leaderboard')
        data = response.json()

        # Подключаемся к БД
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Очищаем таблицу
        cursor.execute('DELETE FROM leaderboard')

        # Добавляем новые данные
        for index, player in enumerate(data, start=1):
            cursor.execute(
                'INSERT INTO leaderboard (rank, name, wins, losses) VALUES (?, ?, ?, ?)',
                (index, player['username'], player['wins'], player['losses'])
            )

        conn.commit()
        conn.close()
        print("Данные успешно обновлены!")
    except Exception as e:
        print(f"Ошибка обновления: {e}")

if __name__ == '__main__':
    update_leaderboard()
