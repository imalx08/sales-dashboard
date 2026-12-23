# Retail sales dashboard
React, FastAPI (REST), SQLite, pandas, NumPy, Docker. Default data is synthetic.

Terminal 1:
    pip install -r requirements.txt
    uvicorn api:app --reload
Terminal 2:
    cd web
    npm install
    npm run dev
Open http://localhost:5173 (API docs: http://localhost:8000/docs)

Docker:
    docker build -t sales .
    docker run -p 8000:8000 sales
Open http://localhost:8000
