import { useEffect, useState } from 'react'
import AuthPage from './components/AuthPage'
import BoardsPage from './components/BoardsPage'
import BoardPage from './components/BoardPage'

export default function App() {
  const [loggedIn, setLoggedIn] = useState(!!localStorage.getItem('access'))
  const [boardId, setBoardId] = useState(null)

  useEffect(() => {
    if (!loggedIn) setBoardId(null)
  }, [loggedIn])

  if (!loggedIn) return <AuthPage onLogin={() => setLoggedIn(true)} />

  if (boardId) {
    return <BoardPage boardId={boardId} onBack={() => setBoardId(null)} onLogout={() => setLoggedIn(false)} />
  }

  return <BoardsPage onOpen={setBoardId} onLogout={() => setLoggedIn(false)} />
}
