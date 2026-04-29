import os
import psycopg2
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

app = FastAPI()

DATABASE_URL = os.environ["DATABASE_URL"]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Tablero de notas</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Segoe UI', system-ui, sans-serif;
            background-color: #f0f2f5;
            color: #1a1a2e;
            min-height: 100vh;
        }}

        header {{
            background-color: #1a1a2e;
            color: #f0f0f0;
            padding: 1.2rem 2rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}

        header h1 {{
            font-size: 1.3rem;
            font-weight: 600;
            letter-spacing: 0.02em;
        }}

        header span {{
            font-size: 0.85rem;
            opacity: 0.6;
        }}

        .container {{
            max-width: 960px;
            margin: 2rem auto;
            padding: 0 1.5rem;
        }}

        .form-section {{
            background: #ffffff;
            border-radius: 8px;
            padding: 1.5rem;
            margin-bottom: 2rem;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
        }}

        .form-section h2 {{
            font-size: 1rem;
            font-weight: 600;
            margin-bottom: 1rem;
            color: #1a1a2e;
        }}

        .form-row {{
            display: flex;
            gap: 0.75rem;
        }}

        .form-row input[type="text"] {{
            flex: 1;
            padding: 0.6rem 0.9rem;
            border: 1px solid #d1d5db;
            border-radius: 6px;
            font-size: 0.95rem;
            outline: none;
            transition: border-color 0.2s;
        }}

        .form-row input[type="text"]:focus {{
            border-color: #4a6cf7;
        }}

        .btn {{
            padding: 0.6rem 1.2rem;
            border: none;
            border-radius: 6px;
            font-size: 0.9rem;
            font-weight: 500;
            cursor: pointer;
            transition: background-color 0.2s;
        }}

        .btn-primary {{
            background-color: #4a6cf7;
            color: #ffffff;
        }}

        .btn-primary:hover {{
            background-color: #3b5de7;
        }}

        .btn-danger {{
            background-color: transparent;
            color: #dc2626;
            font-size: 0.8rem;
            padding: 0.3rem 0.6rem;
            border: 1px solid #fecaca;
            border-radius: 4px;
        }}

        .btn-danger:hover {{
            background-color: #fef2f2;
        }}

        .notes-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
            gap: 1rem;
        }}

        .note-card {{
            background: #ffffff;
            border-radius: 8px;
            padding: 1.2rem;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            border-left: 4px solid #4a6cf7;
            min-height: 120px;
        }}

        .note-card p {{
            font-size: 0.95rem;
            line-height: 1.5;
            color: #374151;
            margin-bottom: 1rem;
            word-break: break-word;
        }}

        .note-footer {{
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}

        .note-date {{
            font-size: 0.78rem;
            color: #9ca3af;
        }}

        .empty-state {{
            text-align: center;
            padding: 3rem 1rem;
            color: #9ca3af;
        }}

        .empty-state p {{
            font-size: 0.95rem;
        }}

        .stats {{
            font-size: 0.85rem;
            color: #6b7280;
            margin-bottom: 1rem;
        }}
    </style>
</head>
<body>
    <header>
        <h1>Tablero de notas</h1>
        <span>Compose Demo</span>
    </header>

    <div class="container">
        <div class="form-section">
            <h2>Nueva nota</h2>
            <form method="post" action="/notas" class="form-row">
                <input type="text" name="contenido" placeholder="Escriba el contenido de la nota" required maxlength="300" autofocus>
                <button type="submit" class="btn btn-primary">Agregar</button>
            </form>
        </div>

        <p class="stats">{total} nota{plural} registrada{plural}</p>

        {notes_html}
    </div>
</body>
</html>
"""


def get_connection():
    return psycopg2.connect(DATABASE_URL)


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notas (
            id SERIAL PRIMARY KEY,
            contenido VARCHAR(300) NOT NULL,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cur.close()
    conn.close()


@app.on_event("startup")
def startup():
    init_db()


@app.get("/", response_class=HTMLResponse)
def index():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, contenido, fecha FROM notas ORDER BY fecha DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    total = len(rows)
    plural = "s" if total != 1 else ""

    if total == 0:
        notes_html = '<div class="empty-state"><p>No hay notas registradas.</p></div>'
    else:
        cards = []
        for row in rows:
            nota_id, contenido, fecha = row
            fecha_fmt = fecha.strftime("%d/%m/%Y %H:%M")
            card = f"""
            <div class="note-card">
                <p>{contenido}</p>
                <div class="note-footer">
                    <span class="note-date">{fecha_fmt}</span>
                    <form method="post" action="/notas/{nota_id}/eliminar">
                        <button type="submit" class="btn btn-danger">Eliminar</button>
                    </form>
                </div>
            </div>
            """
            cards.append(card)
        notes_html = f'<div class="notes-grid">{"".join(cards)}</div>'

    html = HTML_TEMPLATE.format(
        total=total,
        plural=plural,
        notes_html=notes_html,
    )
    return HTMLResponse(content=html)


@app.post("/notas")
def crear_nota(contenido: str = Form(...)):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO notas (contenido) VALUES (%s)", (contenido,))
    conn.commit()
    cur.close()
    conn.close()
    return RedirectResponse(url="/", status_code=303)


@app.post("/notas/{nota_id}/eliminar")
def eliminar_nota(nota_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM notas WHERE id = %s", (nota_id,))
    conn.commit()
    cur.close()
    conn.close()
    return RedirectResponse(url="/", status_code=303)
