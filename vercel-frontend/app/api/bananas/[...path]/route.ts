import { NextRequest, NextResponse } from 'next/server'

const defaultBase = 'https://bananas-football-scout.onrender.com'
const allowedMethods = new Set(['GET', 'POST', 'PUT', 'DELETE'])

async function proxy(request: NextRequest, context: { params: Promise<{ path: string[] }> }) {
  const { path } = await context.params
  if (!allowedMethods.has(request.method)) {
    return NextResponse.json({ error: 'Method not allowed' }, { status: 405 })
  }

  const base = (process.env.NEXT_PUBLIC_API_BASE || defaultBase).replace(/\/$/, '')
  let target: URL
  try {
    target = new URL(`${base}/${path.map(encodeURIComponent).join('/')}${request.nextUrl.search}`)
  } catch {
    return NextResponse.json({ error: 'Invalid API base URL' }, { status: 500 })
  }

  try {
    const upstream = await fetch(target, {
      method: request.method,
      headers: {
        'Content-Type': 'application/json',
        Accept: 'application/json',
        ...(request.headers.get('authorization')
          ? { Authorization: request.headers.get('authorization')! }
          : {}),
      },
      body: request.method === 'GET' ? undefined : await request.text(),
      cache: 'no-store',
      signal: AbortSignal.timeout(45000),
    })

    const body = await upstream.text()
    return new NextResponse(body, {
      status: upstream.status,
      headers: {
        'Content-Type': upstream.headers.get('Content-Type') || 'application/json',
      },
    })
  } catch {
    return NextResponse.json(
      {
        error: 'Scouting service unavailable',
        detail: 'The Bananas FastAPI backend could not be reached (check Render cold start).',
      },
      { status: 502 },
    )
  }
}

export const GET = proxy
export const POST = proxy
export const PUT = proxy
export const DELETE = proxy
