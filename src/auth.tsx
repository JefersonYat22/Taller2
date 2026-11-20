import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react"
import {
  getCurrentUser,
  logout as logoutRequest,
  type Usuario,
} from "./api/users"
import { ApiError, clearToken, getToken, TOKEN_KEY } from "./api/client"

const AuthContext = createContext<{
  user: Usuario | null
  loading: boolean
  error: string
  authenticate: (token: string, user: Usuario) => void
  logout: () => Promise<void>
  retry: () => void
  updateCurrentUser: (user: Usuario) => void
} | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<Usuario | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [attempt, setAttempt] = useState(0)
  useEffect(() => {
    let active = true
    const token = getToken()
    setLoading(true)
    setError("")
    if (!token) {
      setUser(null)
      setLoading(false)
      return
    }
    getCurrentUser()
      .then((value) => {
        if (active && token === getToken()) setUser(value)
      })
      .catch((reason) => {
        if (active && !(reason instanceof ApiError && reason.status === 401)) {
          setError(reason.message)
        }
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [attempt])
  useEffect(() => {
    const reset = () => {
      setUser(null)
      setError("")
      setLoading(false)
    }
    const sync = (event: StorageEvent) => {
      if (event.key === TOKEN_KEY || event.key === null) {
        reset()
        setAttempt((value) => value + 1)
      }
    }
    const revalidate = () => setAttempt((value) => value + 1)
    window.addEventListener("conectauni:unauthorized", reset)
    window.addEventListener("storage", sync)
    window.addEventListener("pageshow", revalidate)
    return () => {
      window.removeEventListener("conectauni:unauthorized", reset)
      window.removeEventListener("storage", sync)
      window.removeEventListener("pageshow", revalidate)
    }
  }, [])
  const authenticate = (token: string, value: Usuario) => {
    localStorage.setItem(TOKEN_KEY, token)
    setUser(value)
    setError("")
    setLoading(false)
  }
  const logout = async () => {
    const pending = logoutRequest()
    clearToken()
    setUser(null)
    setError("")
    setLoading(false)
    window.history.replaceState(null, "", "#signin")
    await pending
  }
  const updateCurrentUser = (value: Usuario) => {
    setUser(value)
  }
  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        error,
        authenticate,
        logout,
        retry: () => setAttempt((value) => value + 1),
        updateCurrentUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const value = useContext(AuthContext)
  if (!value) throw new Error("Falta AuthProvider")
  return value
}
