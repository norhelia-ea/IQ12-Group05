export class APIError extends Error {
  constructor(message: string, public readonly status: number,
    public readonly code: string = "", public readonly retryAfter: number = 2) {
    super(message);
    this.name = "APIError";
  }
}

export async function api<T>(path: string, body?: unknown, method?: "DELETE"): Promise<T> {
  const response = await fetch("/api" + path, {
    credentials: "same-origin",
    headers: body === undefined ? {} : { "Content-Type": "application/json" },
    ...(body === undefined
      ? (method ? { method } : {})
      : { method: "POST", body: JSON.stringify(body) }),
  });
  if (!response.ok) {
    let message = "This request could not be completed.";
    let code = "";
    try {
      const data = await response.json();
      if (typeof data.detail === "string") message = data.detail;
      if (typeof data.code === "string") code = data.code;
    } catch {}
    const delay = Number(response.headers.get("Retry-After"));
    throw new APIError(message, response.status, code, Number.isFinite(delay) ? Math.min(10, Math.max(2, delay)) : 2);
  }
  return response.json();
}
export const params = (team: string, year: number, id?: string) =>
  new URLSearchParams({
    team_id: team,
    year: String(year),
    ...(id ? { finding_id: id } : {}),
  }).toString();
