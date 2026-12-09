import { afterEach, describe, expect, it, vi } from 'vitest'
import { createMonitor, getMonitors } from '../api/client.js'

afterEach(() => vi.unstubAllGlobals())

describe('backend API client', () => {
  it('loads monitors with a bearer token', async () => {
    const monitors = [{ id: 7, name: 'Документация', description: 'Проверка сайта' }]
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify(monitors), { status: 200 }))
    vi.stubGlobal('fetch', fetchMock)

    await expect(getMonitors('test-token')).resolves.toEqual(monitors)
    expect(fetchMock).toHaveBeenCalledWith('/api/monitors/', expect.objectContaining({
      headers: expect.objectContaining({ get: expect.any(Function) }),
    }))
    const headers = fetchMock.mock.calls[0][1].headers
    expect(headers.get('Authorization')).toBe('Bearer test-token')
  })

  it('sends the description when creating a monitor', async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response('{"id":7}', { status: 201 }))
    vi.stubGlobal('fetch', fetchMock)
    const payload = { name: 'Документация', description: 'Проверка сайта', url: 'https://example.com' }

    await createMonitor('test-token', payload)

    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toMatchObject({ description: 'Проверка сайта' })
  })
})
