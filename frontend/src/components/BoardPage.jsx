import { useEffect, useState } from 'react'
import api from '../api'

export default function BoardPage({ boardId, onBack, onLogout }) {
  const [board, setBoard] = useState(null)
  const [newCard, setNewCard] = useState({})
  const [newColumn, setNewColumn] = useState('')
  const [dragging, setDragging] = useState(null)

  async function load() {
    const { data } = await api.get(`/boards/${boardId}/`)
    setBoard(data)
  }

  useEffect(() => { load() }, [boardId])

  async function addCard(e, columnId) {
    e.preventDefault()
    const title = (newCard[columnId] || '').trim()
    if (!title) return
    await api.post('/cards/', { column: columnId, title, position: 0 })
    setNewCard({ ...newCard, [columnId]: '' })
    load()
  }

  async function deleteCard(id) {
    await api.delete(`/cards/${id}/`)
    load()
  }

  async function addColumn(e) {
    e.preventDefault()
    if (!newColumn.trim()) return
    await api.post('/columns/', { board: boardId, title: newColumn.trim(), position: board.columns.length })
    setNewColumn('')
    load()
  }

  async function deleteColumn(id) {
    await api.delete(`/columns/${id}/`)
    load()
  }

  function onDragStart(e, card) {
    setDragging(card)
    e.dataTransfer.effectAllowed = 'move'
  }

  async function onDrop(e, columnId) {
    e.preventDefault()
    if (!dragging || dragging.column === columnId) return
    const target = board.columns.find((c) => c.id === columnId)
    await api.post(`/cards/${dragging.id}/move/`, { column: columnId, position: target.cards.length })
    setDragging(null)
    load()
  }

  if (!board) return <div className="page"><p className="muted">Loading...</p></div>

  return (
    <div className="page wide">
      <header className="topbar">
        <div className="topbar-left">
          <button className="ghost" onClick={onBack}>&larr; Boards</button>
          <h1>{board.title}</h1>
        </div>
        <button className="ghost" onClick={() => { localStorage.clear(); onLogout() }}>Log out</button>
      </header>

      <div className="board">
        {board.columns.map((col) => (
          <div
            key={col.id}
            className="column"
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => onDrop(e, col.id)}
          >
            <div className="column-head">
              <h3>{col.title}</h3>
              <span className="count">{col.cards.length}</span>
              <button className="ghost danger small" onClick={() => deleteColumn(col.id)}>x</button>
            </div>

            <div className="cards">
              {col.cards.map((card) => (
                <div
                  key={card.id}
                  className="card"
                  draggable
                  onDragStart={(e) => onDragStart(e, card)}
                >
                  <p>{card.title}</p>
                  <button className="ghost danger small" onClick={() => deleteCard(card.id)}>x</button>
                </div>
              ))}
            </div>

            <form className="add-card" onSubmit={(e) => addCard(e, col.id)}>
              <input
                placeholder="+ Add a card"
                value={newCard[col.id] || ''}
                onChange={(e) => setNewCard({ ...newCard, [col.id]: e.target.value })}
              />
            </form>
          </div>
        ))}

        <form className="column add-column" onSubmit={addColumn}>
          <input
            placeholder="+ Add a column"
            value={newColumn}
            onChange={(e) => setNewColumn(e.target.value)}
          />
        </form>
      </div>
    </div>
  )
}
