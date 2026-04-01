#!/usr/bin/env python3
"""
sref-watcher.py — следит за index.html и пушит на GitHub при изменении.
"""
import os, time, subprocess, hashlib
from datetime import datetime

REPO_PATH = '/Users/elenauvarova/Library/Mobile Documents/com~apple~CloudDocs/git projects/midjourney-sref-library'
FILE_NAME = 'index.html'
CHECK_INTERVAL = 5

def get_mtime(path):
    try: return os.path.getmtime(path)
    except FileNotFoundError: return None

def get_hash(path):
    try:
        with open(path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    except: return None

def git_push(repo_path, file_name):
    now = datetime.now().strftime('%Y-%m-%d %H:%M')
    for cmd in [
        ['git', 'add', '-A'],  # добавляем все изменения
        ['git', 'commit', '-m', f'Auto-update sref library {now}'],
        ['git', 'push'],
    ]:
        r = subprocess.run(cmd, cwd=repo_path, capture_output=True, text=True)
        out = r.stdout + r.stderr
        if r.returncode != 0:
            if 'nothing to commit' in out or 'nothing added to commit' in out:
                print('  ⚠️  Git: нет изменений для коммита (файл совпадает с репо)')
                return
            print(f'  ❌ Ошибка: {" ".join(cmd)}')
            print(f'     {r.stdout.strip()}')
            print(f'     {r.stderr.strip()}')
            return
    print(f'  ✅ Запушено в {now}')

def main():
    file_path = os.path.join(REPO_PATH, FILE_NAME)
    print(f'👀 Слежу: {file_path}')
    print(f'   Ctrl+C для остановки\n')

    last_hash = get_hash(file_path)
    last_mtime = get_mtime(file_path)

    if last_mtime:
        print(f'📄 Файл найден. MD5: {last_hash[:8]}...')
    else:
        print(f'⚠️  Файл не найден!')

    while True:
        time.sleep(CHECK_INTERVAL)
        cur_mtime = get_mtime(file_path)
        if cur_mtime is None:
            print('⚠️  Файл не найден'); continue

        if cur_mtime != last_mtime:
            cur_hash = get_hash(file_path)
            if cur_hash == last_hash:
                print(f'  ℹ️  Время изменилось но содержимое то же — пропускаю')
                last_mtime = cur_mtime
                continue
            print(f'\n🔄 Изменение в {datetime.now().strftime("%H:%M:%S")} (MD5: {cur_hash[:8]}...)')
            print('  Пушу на GitHub...')
            git_push(REPO_PATH, FILE_NAME)
            last_mtime = cur_mtime
            last_hash = cur_hash

if __name__ == '__main__':
    try: main()
    except KeyboardInterrupt: print('\n👋 Остановлено.')
