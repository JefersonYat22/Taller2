export const API_BASE_URL = (
  import.meta.env.VITE_API_URL || "/api"
).replace(/\/+$/, "")

export const TOKEN_KEY = "conectauni.token"
export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}
export function clearToken() {
  localStorage.removeItem(TOKEN_KEY)
}

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message)
  }
}

export async function apiRequest<T>(
  endpoint: string,
  options?: RequestInit,
): Promise<T> {
  const url = `${API_BASE_URL}${
    endpoint.startsWith("/") ? endpoint : `/${endpoint}`
  }`
  const token = getToken()
  let response: Response
  try {
    response = await fetch(url, {
      ...options,
      signal: options?.signal || AbortSignal.timeout(15000),
      cache: "no-store",
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...(options?.headers || {}),
      },
    })
  } catch {
    throw new Error(
      "No se pudo conectar con el servidor. Comprueba que FastAPI esté disponible.",
    )
  }

  if (!response.ok) {
    let errorDetail = response.statusText
    try {
      const errorJson = await response.json()
      const detail = errorJson.detail
      errorDetail = Array.isArray(detail)
        ? detail
            .map(
              (item: {
                loc?: string[]
                msg: string
              }) =>
                `${item.loc?.slice(1).join(".") || "Campo"}: ${item.msg}`,
            )
            .join(". ")
        : typeof detail === "string"
          ? detail
          : "No se pudo completar la solicitud"
    } catch {
      // response might not be JSON
    }
    if (
      response.status === 401 &&
      token &&
      getToken() === token &&
      endpoint !== "/users/login"
    ) {
      clearToken()
      window.dispatchEvent(new Event("conectauni:unauthorized"))
    }
    throw new ApiError(response.status, errorDetail)
  }

  return response.status === 204 ? undefined as T : response.json()
}
