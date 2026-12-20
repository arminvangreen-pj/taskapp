\# TaskApp — сервер задач с nginx (Windows)



Учебный проект по дисциплине «Разработка клиент-серверных систем».



\## Состав проекта



\- `backend/server.py` — HTTP API на Python (слушает 127.0.0.1:8000)

\- `frontend/` — HTML/CSS/JS с формой добавления и fetch()

\- `nginx/nginx.conf` — конфигурация nginx: `/` отдаёт статику, `/api/` проксирует на бэкенд

\- `README.md` — инструкция запуска (этот файл)

\- `.gitignore` — исключения для Git



\## Маршруты API



| Метод | Маршрут | Описание |

|-------|---------|----------|

| GET | `/api/health` | Состояние сервера (JSON: status, service, time, tasks\_count) |

| GET | `/api/tasks` | Список задач в JSON |

| POST | `/api/tasks` | Добавить задачу, тело запроса: `{"title": "..."}` |



\## Инструкция запуска (Windows)



\### 1. Подготовка



Установите Python 3 (проверка: `python --version`).



Скачайте nginx для Windows с https://nginx.org/en/download.html (Stable version, zip) и распакуйте, например, в `D:\\nginx-1.30.9\\nginx-1.30.9`.



\### 2. Конфигурация nginx



Замените содержимое `conf/nginx.conf` на файл `nginx/nginx.conf` из проекта (или скопируйте блок `server` оттуда). В нём должно быть:



```nginx

server {

&#x20;   listen       80;

&#x20;   server\_name  localhost;



&#x20;   root   C:/taskapp/frontend;

&#x20;   index  index.html;



&#x20;   location / {

&#x20;       try\_files $uri $uri/ =404;

&#x20;   }



&#x20;   location /api/ {

&#x20;       proxy\_pass http://127.0.0.1:8000;

&#x20;       proxy\_http\_version 1.1;

&#x20;       proxy\_set\_header Host $host;

&#x20;       proxy\_set\_header X-Real-IP $remote\_addr;

&#x20;       proxy\_set\_header X-Forwarded-For $proxy\_add\_x\_forwarded\_for;

&#x20;   }

}

