<img width="1468" height="758" alt="Screenshot 2026-12-23 at 7 00 10 PM" src="https://github.com/user-attachments/assets/c83ff678-1d46-487e-bfad-0139dcff722c" />

# Retail sales dashboard
React, FastAPI (REST), SQLite, pandas, NumPy, Docker. Default data is synthetic.

## Run locally
Terminal 1:

```
pip install -r requirements.txt
uvicorn api:app --reload
```

Terminal 2:

```
cd web
npm install
npm run dev
```

Open http://localhost:5173 (API docs: http://localhost:8000/docs)

## Run with Docker

```
docker build -t sales .
docker run -p 8000:8000 sales
```

Open http://localhost:8000
