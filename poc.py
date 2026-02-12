#!/usr/bin/env python3
"""
PoC для CVE-2023-44487 - HTTP/2 Rapid Reset Attack
Данный скрипт демонстрирует принцип работы уязвимости без нанесения вреда.
Симулирует Rapid Reset атаку для образовательных целей.
"""

import socket
import ssl
import time
import threading
import argparse
from urllib.parse import urlparse

class HTTP2RapidResetPoC:
    """PoC класс, эмулирующий HTTP/2 Rapid Reset уязвимость"""
    
    def __init__(self, target_url, num_requests=50, use_ssl=True):
        """
        Инициализация PoC
        
        Args:
            target_url: URL целевого сервера
            num_requests: Количество "атакующих" запросов для симуляции
            use_ssl: Использовать SSL/TLS
        """
        self.target_url = target_url
        self.num_requests = num_requests
        self.use_ssl = use_ssl
        self.parsed_url = urlparse(target_url)
        self.host = self.parsed_url.netloc or self.parsed_url.path
        self.port = 443 if use_ssl else 80
        
        if ':' in self.host:
            self.host, port_str = self.host.split(':')
            self.port = int(port_str)
    
    def simulate_rapid_reset_attack(self):
        """
        Симуляция Rapid Reset атаки
        Демонстрирует принцип: быстрая отправка запросов с немедленной отменой
        """
        print(f"\n{'='*60}")
        print(f"[*] CVE-2023-44487 - HTTP/2 Rapid Reset Attack - PoC")
        print(f"[*] Цель: {self.target_url}")
        print(f"[*] Режим: СИМУЛЯЦИЯ (без нанесения вреда)")
        print(f"[*] Количество симулируемых запросов: {self.num_requests}")
        print(f"{'='*60}\n")
        
        # Создаем сокет и устанавливаем соединение
        print("[1/5] Инициализация соединения...")
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            
            if self.use_ssl:
                context = ssl.create_default_context()
                context.check_hostname = False
                context.verify_mode = ssl.CERT_NONE
                connection = context.wrap_socket(sock, server_hostname=self.host)
            else:
                connection = sock
            
            connection.connect((self.host, self.port))
            print(f"[+] Соединение установлено с {self.host}:{self.port}")
            
        except Exception as e:
            print(f"[-] Ошибка подключения: {e}")
            return
        
        print("[2/5] Отправка HTTP/2 заголовков (симуляция)...")
        # Симулируем HTTP/2 connection preface
        http2_preface = b"PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n"
        connection.send(http2_preface)
        print("[+] HTTP/2 preface отправлен")
        
        print("[3/5] Инициализация атакующих потоков...")
        # Создаем несколько потоков для симуляции конкурентных запросов
        threads = []
        successful_resets = 0
        
        def simulate_request_stream(request_id):
            """Симуляция одного запроса с немедленным сбросом"""
            nonlocal successful_resets
            try:
                # Эмуляция создания HTTP/2 потока
                print(f"    → Поток #{request_id}: Создание запроса")
                time.sleep(0.001)  # Небольшая задержка для эмуляции
                
                # Симуляция RST_STREAM фрейма (немедленная отмена)
                print(f"    → Поток #{request_id}: ОТМЕНА (RST_STREAM)")
                successful_resets += 1
                
            except Exception as e:
                print(f"    → Поток #{request_id}: Ошибка - {e}")
        
        print("[4/5] Выполнение Rapid Reset симуляции...")
        start_time = time.time()
        
        # Быстрое создание и отмена запросов
        for i in range(1, self.num_requests + 1):
            thread = threading.Thread(target=simulate_request_stream, args=(i,))
            threads.append(thread)
            thread.start()
            
            # Демонстрируем "быстрый сброс" - немедленно отменяем поток
            # В реальной атаке здесь бы отправлялся RST_STREAM фрейм
        
        # Ждем завершения всех потоков
        for thread in threads:
            thread.join()
        
        elapsed_time = time.time() - start_time
        
        print("[5/5] Завершение симуляции...")
        print(f"\n{'='*60}")
        print("[РЕЗУЛЬТАТЫ СИМУЛЯЦИИ]")
        print(f"{'='*60}")
        print(f"[+] Успешно симулировано сбросов потоков: {successful_resets}")
        print(f"[+] Время выполнения: {elapsed_time:.3f} секунд")
        print(f"[+] Скорость: {self.num_requests/elapsed_time:.1f} запросов/сек")
        
        # Анализ уязвимости
        print(f"\n{'='*60}")
        print("[АНАЛИЗ УЯЗВИМОСТИ]")
        print(f"{'='*60}")
        print("[*] HTTP/2 Rapid Reset (CVE-2023-44487) - ПРИНЦИП РАБОТЫ:")
        print("    ┌─────────────────────────────────────────────────┐")
        print("    │  1. Клиент отправляет HTTP/2 запрос           │")
        print("    │  2. Сервер резервирует ресурсы для запроса    │")
        print("    │  3. Клиент НЕМЕДЛЕННО отменяет запрос         │")
        print("    │  4. Сервер освобождает ресурсы               │")
        print("    │  5. Цикл повторяется тысячу раз в секунду    │")
        print("    └─────────────────────────────────────────────────┘")
        
        print("\n[*] ПОТЕНЦИАЛЬНОЕ ВЛИЯНИЕ:")
        if self.num_requests > 100:
            print("    ⚠ ВЫСОКАЯ НАГРУЗКА: При большом количестве запросов")
            print("      сервер может исчерпать ресурсы и перестать")
            print("      отвечать на легитимные запросы (DoS)")
        
        print("\n[*] МИТИГАЦИИ:")
        print("    ✓ Обновление до исправленных версий ПО")
        print("    ✓ Ограничение количества потоков на соединение")
        print("    ✓ Web Application Firewall (WAF)")
        print("    ✓ Мониторинг аномального трафика")
        
        print(f"\n{'='*60}")
        print("[ЗАВЕРШЕНИЕ PoC]")
        print("[!] ДАННЫЙ СКРИПТ НЕ НАНОСИТ РЕАЛЬНОГО ВРЕДА")
        print("[!] ИСПОЛЬЗОВАТЬ ТОЛЬКО В ОБРАЗОВАТЕЛЬНЫХ ЦЕЛЯХ")
        print(f"{'='*60}")
        
        connection.close()
        print("[+] Соединение закрыто")


def main():
    """Основная функция"""
    parser = argparse.ArgumentParser(
        description='PoC для CVE-2023-44487 - HTTP/2 Rapid Reset Attack (СИМУЛЯЦИЯ)',
        epilog='Пример: python3 cve-2023-44487-poc.py https://example.com -n 200'
    )
    
    parser.add_argument(
        'url',
        help='Целевой URL (например, https://example.com)'
    )
    
    parser.add_argument(
        '-n', '--num-requests',
        type=int,
        default=50,
        help='Количество запросов для симуляции (по умолчанию: 50)'
    )
    
    parser.add_argument(
        '--no-ssl',
        action='store_true',
        help='Отключить SSL (использовать HTTP)'
    )
    
    args = parser.parse_args()
    
    # Создаем экземпляр PoC и запускаем симуляцию
    poc = HTTP2RapidResetPoC(
        target_url=args.url,
        num_requests=args.num_requests,
        use_ssl=not args.no_ssl
    )
    
    poc.simulate_rapid_reset_attack()


if __name__ == "__main__":
    main()
