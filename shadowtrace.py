import os
import sys
import urllib.request
import urllib.parse
import re
from bs4 import BeautifulSoup

BANNER = """
███████╗██╗  ██╗ █████╗ ██████╗  ██████╗ ██╗    ██╗████████╗██████╗  █████╗  ██████╗███████╗
██╔════╝██║  ██║██╔══██╗██╔══██╗██╔═══██╗██║    ██║╚══██╔══╝██╔══██╗██╔══██╗██╔════╝██╔════╝
███████╗███████║███████║██║  ██║██║   ██║██║ █╗ ██║   ██║   ██████╔╝███████║██║     █████╗  
╚════██║██╔══██║██╔══██║██║  ██║██║   ██║██║███╗██║   ██║   ██╔══██╗██╔══██║██║     ██╔══╝  
███████║██║  ██║██║  ██║██████╔╝╚██████╔╝╚███╔███╔╝   ██║   ██║  ██║██║  ██║╚██████╗███████╗
╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝  ╚═════╝  ╚══╝╚══╝    ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚══════╝

  [=]------------          ShadowTrace OSINT Framework          ------------[=]
  [=]------------         global vehicle reconnaissance         ------------[=]
"""

GREEN = "\033[92m"
RED = "\033[91m"
RESET = "\033[0m"
YELLOW = "\033[93m"
CYAN = "\033[96m"

def clear_screen():
    os.system('clear')

def detect_country_format(plate):
    if re.match(r'^[А-ЯA-Z]\d{3}[А-ЯA-Z]{2}\d{2,3}$', plate):
        return "Российская Федерация (Стандартный тип 1)"
    elif re.match(r'^[A-Z]{1,3}[A-Z\-]{1,2}\d{1,4}$', plate) or re.match(r'^[A-Z]{2}\d{3}[A-Z]{2}$', plate):
        return "Страна Евросоюза (ЕС / СЕЕ)"
    elif len(plate) >= 6 and len(plate) <= 7 and any(c.isdigit() for c in plate) and any(c.isalpha() for c in plate):
        return "Северная Америка (США / Канада)"
    else:
        return "Международный / Нестандартный формат"

def global_car_trace(plate):
    plate_clean = plate.replace(" ", "").replace("-", "").upper()
    print(f"\n{CYAN}[*] Фаза 3: Глобальный OSINT-анализ номера '{plate_clean}'...{RESET}")
    
    format_info = detect_country_format(plate_clean)
    print(f"[+] Анализ структуры: {GREEN}{format_info}{RESET}")
    print(f"[+] Подключение к глобальной поисковой сети...")
    
    url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(plate_clean)}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=7) as response:
            html = response.read()
            soup = BeautifulSoup(html, 'html.parser')
            results = soup.find_all('div', class_='result__body')
            
            if results:
                print(f"    └── [{GREEN}ГЛОБАЛЬНЫЕ СЛЕДЫ НАЙДЕНЫ{RESET}] Найдено совпадений в сети: {len(results)}")
                print(f"\n[+] {CYAN}Прямые ссылки на источники для анализа:{RESET}")
                
                counter = 0
                for res in results:
                    link_tag = res.find('a', class_='result__url') or res.find('a')
                    if link_tag and link_tag.get('href'):
                        href = link_tag['href']
                        if "uddg=" in href:
                            href = urllib.parse.unquote(href.split('uddg=')[1].split('&')[0])
                        
                        counter += 1
                        print(f"    ├── [{counter}] {GREEN}{href}{RESET}")
                        if counter >= 5:
                            break
            else:
                print(f"    └── [{YELLOW}ИНФОРМАЦИЯ{RESET}] Прямых текстовых совпадений через основной шлюз не найдено.")
                print(f"\n[+] {CYAN}Сгенерирована прямая ссылка для ручного анализа в браузере:{RESET}")
                web_search = f"https://duckduckgo.com/?q={urllib.parse.quote(plate_clean)}+автомобиль"
                print(f"    └── {GREEN}{web_search}{RESET}")
                
    except Exception as e:
        print(f"    └── [{RED}ОШИБКА СЕТИ{RESET}] Не удалось отправить запрос: {e}")

def main():
    clear_screen()
    print(f"{CYAN}{BANNER}{RESET}")
    print("[1] Международный поиск по номеру машины (Global Car Trace)")
    print("[0] Выход")
    
    try:
        choice = input("\nshadowtrace@recon:~# ")
        if choice == "1":
            plate = input("Введите номер машины для глобального поиска: ")
            if plate:
                global_car_trace(plate)
        elif choice == "0":
            print("[*] Сессия ShadowTrace успешно завершена.")
            sys.exit(0)
        else:
            print(f"{RED}[-] Ошибка: неверный выбор.{RESET}")
    except KeyboardInterrupt:
        print(f"\n{RED}[-] Операция прервана оператором.{RESET}")

if __name__ == "__main__":
    main()
