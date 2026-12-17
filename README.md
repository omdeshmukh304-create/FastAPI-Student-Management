# FastAPI Student Management

A student management system built with **FastAPI** (REST API backend) and a **Streamlit** admin UI. The backend handles all data: validation, CRUD operations, search, sorting, and pagination. The frontend only talks to it over HTTP.

- The backend stores students in a JSON file and provides a REST API (create, read, update, delete, search, sort, paginate).
- The frontend is a Streamlit admin panel with a green top bar, a dark sidebar, a student form, and a student table with **Update** buttons.

## Features

- **Statistics**: total students, average marks, number of courses, highest marks.
- **Student**
  - Add a new student with the form (ID, first and last name, age, course, marks, email).
  - Click **Update** on any row to load that student into the form, then save or delete.
  - Search the table, choose how many rows to show (10, 25, 50), and page through results.
- Backend status indicator in the sidebar.

## Project structure

```
Fast API/
├── main.py              # FastAPI backend: all endpoints and validation
├── students.json        # Data file (the backend reads and writes it)
├── pydantic_practice.py # Practice file from learning FastAPI and Pydantic
├── requirements.txt     # Backend packages
├── README.md
├── .gitignore
└── frontend/            # Streamlit UI (reads data only through the FastAPI API)
    ├── app.py           # Entry point: top bar, sidebar menu, page routing
    ├── config.py        # Backend URL, menu items, course list
    ├── api_client.py    # The only file that calls the FastAPI backend
    ├── helpers.py       # Validation patterns, grades, name helpers
    ├── ui.py            # Theme (CSS) and small HTML components
    ├── requirements.txt # Frontend packages
    ├── .streamlit/config.toml
    └── views/
        ├── student.py    # Student form and table
        └── statistics.py # Statistics boxes
```

The Streamlit app never reads `students.json` itself. All data comes from the FastAPI endpoints.

## Setup

You need Python 3.10 or newer.

```bash
# 1. Create and activate a virtual environment (in the project folder)
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS / Linux:
# source venv/bin/activate

# 2. Install the backend and frontend packages
pip install -r requirements.txt
pip install -r frontend/requirements.txt
```

## Running the app

Use two terminals, both in the project folder.

**Terminal 1: start the backend**

```bash
uvicorn main:app --reload --port 8000
```

Check it works:
- API docs: <http://127.0.0.1:8000/docs>
- Raw data: <http://127.0.0.1:8000/students>

**Terminal 2: start the frontend**

```bash
cd frontend
streamlit run app.py
```

Open <http://localhost:8501>. The sidebar shows **Backend online** when the connection works.

> Start the backend first. If it is not running, the frontend shows an error.

To use a different backend address, set the `BACKEND_URL` environment variable before starting Streamlit:

```powershell
$env:BACKEND_URL = "http://127.0.0.1:9000"   # PowerShell
```

```bash
export BACKEND_URL=http://127.0.0.1:9000     # macOS / Linux
```

## Backend API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Health check |
| GET | `/students` | All students (dict keyed by ID) |
| GET | `/student/{student_id}` | One student |
| GET | `/filter?course=Python` | Students in one course |
| GET | `/sort?sort_by=marks&order=desc` | Sorted list. `sort_by`: marks, name, age. `order`: asc, desc |
| GET | `/paginate?page=1&limit=5` | One page of students |
| POST | `/create` | Create a student |
| PUT | `/update/{student_id}` | Update some fields (partial updates are allowed) |
| DELETE | `/delete/{student_id}` | Delete a student |

Example body for `POST /create`:

```json
{
  "id": "S006",
  "name": "Ananya Rao",
  "age": 22,
  "course": "Cloud Computing",
  "marks": 77,
  "email": "ananya@example.com"
}
```

Example body for `PUT /update/S006` (send only the fields that change):

```json
{ "marks": 95 }
```

### Validation rules

- **id**: letters, numbers, `_` or `-`, up to 20 characters. Must be unused when creating.
- **name**: 2 to 50 characters, letters and spaces only. Stored in title case.
- **age**: 1 to 99. **marks**: 0 to 100. **email**: a valid email address.
- **grade** is calculated from marks: A+ (90+), A (80+), B (70+), C (60+), F (below 60). It is not stored.

## Troubleshooting

| Problem | Fix |
|---|---|
| **Backend offline** in the sidebar | Start the backend (`uvicorn main:app --reload --port 8000`) and check the address matches `BACKEND_URL`. |
| `ImportError: cannot import name 'BaseModel' from 'pydantic'` | There is a file named `pydantic.py` in the project folder. Rename it (this project uses `pydantic_practice.py`). |
| `ModuleNotFoundError` (streamlit, fastapi, ...) | The virtual environment is not active. Activate it and run the `pip install` commands again. |
| `Address already in use` | Another program uses the port. Use a different port, e.g. `--port 8001` (and set `BACKEND_URL`), or `streamlit run app.py --server.port 8502`. |
| Changes do not show up in the table | Reload the browser page. The frontend caches reads for 10 seconds. |
| `422` error when saving | The data broke a rule (see above). The message says which field. |
| `400 ... already exists` | Choose a different student ID. |

## Publishing to GitHub

The `venv/` folder and cache files are excluded by `.gitignore`, so only the source code is uploaded.

1. Create an empty repository on GitHub (no README, no .gitignore, no license, so the first push has no conflicts).
2. In a terminal, from the project folder (`Fast API`):

```bash
git init
git add .
git commit -m "Initial commit: Student Management (FastAPI + Streamlit)"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

Replace `<your-username>` and `<your-repo>` with your own values. The first `git push` may ask you to sign in with your GitHub account or a personal access token.

> `students.json` contains sample data and is uploaded with the code. Delete the sample records before pushing if you do not want them public.

## Notes

- `students.json` is plain JSON. This is fine for learning, but a real app would use a database such as SQLite or PostgreSQL.
- The app has no login. Anyone who can reach the backend can change the data. Add authentication before you put it online.
- Business rules live in `main.py`. The frontend repeats the same checks so the form can warn early, but the backend is the final check.
