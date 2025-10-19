#!/usr/bin/env python3
import http.server
import socketserver
import urllib.parse
import os


class WebStoreHandler(http.server.SimpleHTTPRequestHandler):
    """Обработчик HTTP запросов для веб-магазина"""

    def do_GET(self):
        """Обработка GET запросов"""
        print(f"GET запрос получен: {self.path}")

        if self.path == '/':
            self.serve_index()

        elif self.path.startswith('/static/'):
            self.serve_static_file()

        else:
            self.serve_contacts()

    def do_POST(self):
        """Обработка POST запросов"""
        print(f"POST запрос получен: {self.path}")

        content_length = int(self.headers.get('Content-Length', 0))

        post_data = self.rfile.read(content_length)
        parsed_data = urllib.parse.parse_qs(post_data.decode('utf-8'))

        print("=" * 50)
        print("POST ДАННЫЕ ОТ ПОЛЬЗОВАТЕЛЯ:")
        for key, value in parsed_data.items():
            print(f"{key}: {value[0]}")
        print("=" * 50)

        self.send_response(303)
        self.send_header('Location', '/contacts')
        self.end_headers()

    def serve_index(self):
        """Отправляет главную страницу"""
        self.serve_file('templates/index.html', 'text/html')

    def serve_contacts(self):
        """Отправляет страницу контактов"""
        self.serve_file('templates/contacts.html', 'text/html')

    def serve_static_file(self):
        """Отправляет статические файлы (CSS, JS)"""
        file_path = self.path[1:]  # Убираем первый слеш

        if self.path.endswith('.css'):
            content_type = 'text/css'
        elif self.path.endswith('.js'):
            content_type = 'application/javascript'
        else:
            content_type = 'text/plain'

        self.serve_file(file_path, content_type)

    def serve_file(self, file_path, content_type):
        """Отправляет файл клиенту"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Файл не найден: {file_path}")

            with open(file_path, 'rb') as file:
                content = file.read()

            self.send_response(200)
            self.send_header('Content-type', f'{content_type}; charset=utf-8')
            self.send_header('Content-Length', str(len(content)))
            self.end_headers()

            self.wfile.write(content)
            print(f"Успешно отправлен файл: {file_path}")

        except FileNotFoundError:
            print(f"Файл не найден: {file_path}")
            self.send_error(404, "File not found")
        except Exception as e:
            print(f"Ошибка при чтении файла {file_path}: {e}")
            self.send_error(500, f"Internal Server Error: {e}")


def main():
    """Основная функция запуска веб-сервера"""
    PORT = 8000

    handler = WebStoreHandler

    with socketserver.TCPServer(("", PORT), handler) as httpd:
        print("=" * 60)
        print("ВЕБ-ПРИЛОЖЕНИЕ ЗАПУЩЕНО")
        print("=" * 60)
        print(f"Сервер запущен на порту: {PORT}")
        print("")
        print("Доступные пути:")
        print("  http://localhost:8000/         - Главная страница")
        print("  http://localhost:8000/contacts - Страница контактов")
        print("  Любой другой путь              - Страница контактов")
        print("")
        print("Для остановки сервера нажмите Ctrl+C")
        print("=" * 60)

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nСервер остановлен")


if __name__ == "__main__":
    main()
