# Kanban Board

![Kanban-Board live site](https://github.com/user-attachments/assets/d8e68bb3-5dda-4d5d-815d-278417061cc4)

**Live demo:** https://kanban-board-zerox.vercel.app

A Trello-style task board. Every user signs up, creates boards, and drags cards between columns. Full-stack: Django REST Framework API with JWT auth, and a React (Vite) frontend.

## Features

- Register and sign in with JWT (access + refresh tokens)
- Each user sees only their own boards
- New boards start with To Do, In Progress, Done columns
- Add, edit and delete columns and cards
- Drag and drop cards between columns, saved to the API
- API tests covering auth, per-user privacy and card moves
- Docker setup with one command

## Tech stack

- Backend: Django 5, Django REST Framework, SimpleJWT, SQLite
- Frontend: React 19, Vite, Axios (plain HTML5 drag and drop, no extra libraries)
- Docker: multi-stage build, nginx serves the frontend

## Project structure

```
kanban-board/
├── backend/          Django project (kanban_backend) + boards app
│   ├── boards/       models, serializers, views, tests
│   └── manage.py
├── frontend/         React + Vite app
│   └── src/
│       ├── api.js    Axios instance with JWT interceptors
│       └── components/
└── docker-compose.yml
```

## Run locally

You need Python 3.10+ and Node 18+.

Backend (terminal 1):

```
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Frontend (terminal 2):

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 and create an account.

## Run with Docker

```
docker compose up --build
```

Frontend on http://localhost:3000, API on http://localhost:8000.

## Run the tests

```
cd backend
python manage.py test
```

9 tests: registration, login, auth-required, default columns, per-user board privacy, card create, moving cards, and blocking moves into another user's column.

## API endpoints

| Method | Endpoint | What it does |
|--------|----------|--------------|
| POST | /api/auth/register/ | Create account |
| POST | /api/auth/login/ | Get JWT access + refresh tokens |
| POST | /api/auth/refresh/ | Refresh the access token |
| GET/POST | /api/boards/ | List your boards / create one |
| GET/PUT/DELETE | /api/boards/:id/ | One board with its columns and cards |
| GET/POST | /api/columns/ | List your columns / create one |
| PUT/DELETE | /api/columns/:id/ | Rename or delete a column |
| GET/POST | /api/cards/ | List your cards / create one |
| PUT/DELETE | /api/cards/:id/ | Edit or delete a card |
| POST | /api/cards/:id/move/ | Move a card to a column and position (drag and drop) |

Every endpoint except register and login needs `Authorization: Bearer <access token>`, and every query is scoped to the logged-in user.

## Author

Mohammed Hany - https://github.com/mohammedhany01
