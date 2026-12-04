import { useEffect, useState } from 'react'
import api from '../api'

export default function BoardsPage({ onOpen, onLogout }) {
  const [boards, setBoards] = useState([])
  const [title, setTitle] = useState('')

  async function load() {
    const { data } = await api.get('/boards/')
    setBoards(data)
  }

  useEffect(() => { load() }, [])

  async function createBoard(e) {
    e.preventDefault()
    if (!title.trim()) return
    await api.post('/boards/', { title: title.trim() })
    setTitle('')
    load()
  }

  async function removeBoard(id) {
    await api.delete(`/boards/${id}/`)
    load()
  }

  function logout() {
    localStorage.clear()
    onLogout()
  }

  return (
    <div className="page">
      <header className="topbar">
        <h1>My Boards</h1>
        <button className="ghost" onClick={logout}>Log out</button>
      </header>

      <form className="new-board" onSubmit={createBoard}>
        <input
          placeholder="New board title..."
          value={title}
          onChange={(e) => setTitle(e.target.value)}
        />
        <button type="submit">Create</button>
      </form>

      <div className="boards-grid">
        {boards.map((b) => (
          <div key={b.id} className="board-tile" onClick={() => onOpen(b.id)}>
            <h3>{b.title}</h3>
            <p className="muted">{b.columns.length} columns</p>
            <button
              className="ghost danger"
              onClick={(e) => { e.stopPropagation(); removeBoard(b.id) }}
            >
              Delete
            </button>
          </div>
        ))}
        {boards.length === 0 && <p className="muted">No boards yet. Create your first one above.</p>}
      </div>
    </div>
  )
}
