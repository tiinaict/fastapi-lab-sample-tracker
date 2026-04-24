from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import sqlite3

app = FastAPI()

DATABASE = "samples.db"


class Sample(BaseModel):
    sample_name: str
    sample_type: str
    analysis_method: str
    status: str


class StatusUpdate(BaseModel):
    status: str


def create_table():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS samples (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sample_name TEXT NOT NULL,
            sample_type TEXT NOT NULL,
            analysis_method TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


create_table()


@app.get("/", response_class=HTMLResponse)
def read_root():
    return """
    <html>
        <head>
            <title>Lab Sample API</title>
        </head>
        <body>
            <h1>Laboratory Sample Tracker API</h1>
            <p>This is a simple FastAPI project for managing laboratory samples.</p>

            <h2>Endpoints</h2>
            <ul>
                <li>POST /samples - Add sample</li>
                <li>GET /samples - Get all samples</li>
                <li>GET /samples/{id} - Get one sample</li>
                <li>PUT /samples/{id} - Update status</li>
                <li>DELETE /samples/{id} - Delete sample</li>
            </ul>

            <p><a href="/docs">Open API Docs</a></p>
        </body>
    </html>
    """

@app.post("/samples")
def add_sample(sample: Sample):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO samples (sample_name, sample_type, analysis_method, status)
        VALUES (?, ?, ?, ?)
    """, (
        sample.sample_name,
        sample.sample_type,
        sample.analysis_method,
        sample.status
    ))

    conn.commit()
    conn.close()

    return {"message": "Sample added successfully"}


@app.get("/samples")
def get_samples():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM samples")
    rows = cursor.fetchall()

    conn.close()

    samples = []

    for row in rows:
        samples.append({
            "id": row[0],
            "sample_name": row[1],
            "sample_type": row[2],
            "analysis_method": row[3],
            "status": row[4]
        })

    return samples


@app.get("/samples/{sample_id}")
def get_sample_by_id(sample_id: int):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM samples WHERE id = ?", (sample_id,))
    row = cursor.fetchone()

    conn.close()

    if row is None:
        return {"message": "Sample not found"}

    return {
        "id": row[0],
        "sample_name": row[1],
        "sample_type": row[2],
        "analysis_method": row[3],
        "status": row[4]
    }


@app.put("/samples/{sample_id}")
def update_sample_status(sample_id: int, update: StatusUpdate):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE samples
        SET status = ?
        WHERE id = ?
    """, (update.status, sample_id))

    conn.commit()
    conn.close()

    return {"message": "Sample status updated"}


@app.delete("/samples/{sample_id}")
def delete_sample(sample_id: int):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM samples WHERE id = ?", (sample_id,))

    conn.commit()
    conn.close()

    return {"message": "Sample deleted"}