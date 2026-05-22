# ==================================
# Persistent Notes API with fastAPI
# ==================================

""" A FastAPI web service that manages a collection of notes using SQLite. 
Each note has a unique ID, title, body text, creation timestamp, and a boolean is_complete flag. 
The app must support full CRUD operations and persist data across server restarts without JSON files.
"""

from fastapi import FastAPI, HTTPException, status, Response
from contextlib import asynccontextmanager
from database import init_db, get_db
import sqlite3

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/")
def home():
    return {"status": "healthy"}

@app.get('/notes')
def display_notes():

    con = get_db()
    try:
        cur = con.execute("SELECT * FROM notes")
        notes = [dict(row) for row in cur.fetchall()]
        return notes
    except sqlite3.Error as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")
    finally:
        con.close()

@app.get('/notes/{note_id}')
def get_note_by_id(note_id: int):
    
    con = get_db()
    try:
        get_note = con.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
        if not get_note:
            raise HTTPException(status_code=404, detail="Note not found")
        return dict(get_note)
    except sqlite3.Error as e:
        raise HTTPException(500, f"Database error: {e}")
    finally:
        con.close()

@app.post('/notes', status_code=status.HTTP_201_CREATED)
def create_note(title: str, content: str = ""):
    if not title.strip():
        raise HTTPException(status_code=400, detail="Title can not be empty.")

    con = get_db()
    try:
        cur = con.execute(
            "INSERT INTO notes (title, content) VALUES (?, ?)",
            (title, content)
        )
        con.commit()
        new_id = cur.lastrowid

        # fetch the exact record you just inserted
        note = con.execute("SELECT * FROM notes WHERE id = ?", (new_id,)).fetchone()
        return dict(note) if note else None
    except sqlite3.Error as e:
        raise HTTPException(500, f"Database error: {e}")
    finally:
        con.close()

@app.put('/notes/{note_id}')
def update_note(note_id: int, title: str = None, content: str = None, is_complete: bool = None):

    con = get_db()
    try:
        # 1. Build update clauses and values based on provided fields
        updates = []
        values = []

        if title is not None:
            updates.append("title = ?")
            values.append(title)
        if content is not None:
            updates.append("content = ?")
            values.append(content)
        if is_complete is not None:
            updates.append("is_complete = ?")
            values.append(int(is_complete))

        if not updates:
            raise HTTPException(400, detail="At least one field must be provided to update.")
        
        # 2. append the WHERE clause value
        values.append(note_id)
        query = f"UPDATE notes SET {', '.join(updates)} WHERE id = ?"

        # 3. Execute and commit
        cur = con.execute(query, values)
        con.commit()

        # 4. Verify the record actually existed
        if cur.rowcount == 0:
            raise HTTPException(404, detail="Note not found")
        
        # 5. Fetch and return the updated record
        updated = con.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
        return dict(updated)
    except sqlite3.Error as e:
        raise HTTPException(500, detail=f"Database error: {e}")
    finally:
        con.close()

@app.delete('/notes/{note_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id: int):

    con = get_db()
    try:
        cur = con.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        con.commit()

        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Note not found")
        
        return Response(status_code=204)
    
    except sqlite3.Error as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")
    finally:
        con.close()