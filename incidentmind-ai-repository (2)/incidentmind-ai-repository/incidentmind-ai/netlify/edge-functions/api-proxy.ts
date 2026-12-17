export default async (request: Request): Promise<Response> => {
  const apiBase = Netlify.env.get("API_BASE_URL")?.trim();
  if (!apiBase) {
    return Response.json(
      { detail: "API_BASE_URL is not configured for this Netlify site." },
      { status: 503 },
    );
  }

  let upstream: URL;
  try {
    const incoming = new URL(request.url);
    const base = new URL(apiBase);
    if (base.protocol !== "https:" && base.protocol !== "http:") {
      throw new Error("Unsupported API URL protocol");
    }
    upstream = new URL(`${incoming.pathname}${incoming.search}`, base.origin);
  } catch {
    return Response.json(
      { detail: "API_BASE_URL must be a valid HTTP(S) backend URL." },
      { status: 500 },
    );
  }

  const headers = new Headers(request.headers);
  headers.delete("host");
  headers.delete("connection");
  headers.delete("content-length");

  const hasBody = request.method !== "GET" && request.method !== "HEAD";
  const body = hasBody ? await request.arrayBuffer() : undefined;
  return fetch(
    new Request(upstream, {
      method: request.method,
      headers,
      body,
      redirect: "manual",
    }),
  );
};
