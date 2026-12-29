import { beforeEach, describe, expect, it, vi } from "vitest";

const reply = (status: number, body: unknown = {}) =>
  new Response(status === 204 ? null : JSON.stringify(body), { status });

/** A fresh module each time, because it remembers a refresh in progress. */
async function load() {
  vi.resetModules();
  return import("./api");
}

describe("api", () => {
  const fetchMock = vi.fn();
  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
  });

  it("renews an expired session once for several requests, then retries each", async () => {
    let expired = true;
    fetchMock.mockImplementation(async (url: string) => {
      if (url === "/api/auth/refresh") {
        expired = false;
        return reply(200);
      }
      return expired ? reply(401, { detail: "Expired" }) : reply(200, { url });
    });
    const { api } = await load();
    const results = await Promise.all([api("/a"), api("/b")]);
    expect(results).toEqual([{ url: "/api/a" }, { url: "/api/b" }]);
    const renewals = fetchMock.mock.calls.filter(([url]) => url === "/api/auth/refresh");
    expect(renewals).toHaveLength(1);
  });

  it("reports 401 when the session cannot be renewed", async () => {
    fetchMock.mockImplementation(async () => reply(401, { detail: "Sign in", code: "unauthorized" }));
    const { api } = await load();
    await expect(api("/a")).rejects.toMatchObject({ status: 401, message: "Sign in" });
  });

  it("does not try to renew after a wrong password", async () => {
    fetchMock.mockImplementation(async () => reply(401, { detail: "Wrong password" }));
    const { signIn } = await load();
    await expect(signIn("a@example.com", "x")).rejects.toThrow("Wrong password");
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it("renews before a request when the session is old", async () => {
    localStorage.setItem("session-refreshed-at", String(Date.now() - 13 * 60 * 1000));
    fetchMock.mockImplementation(async () => reply(200, {}));
    const { api } = await load();
    await api("/problems");
    expect(fetchMock.mock.calls.map(([url]) => url)).toEqual([
      "/api/auth/refresh",
      "/api/problems",
    ]);
  });

  it("shows the validation message without its prefix", async () => {
    fetchMock.mockImplementation(async () =>
      reply(422, { errors: [{ msg: "Value error, Links must start with https://" }] }),
    );
    const { api } = await load();
    await expect(api("/a")).rejects.toThrow(/^Links must start/);
  });

  it("explains a reply that is not JSON", async () => {
    fetchMock.mockImplementation(async () => new Response("<html>", { status: 502 }));
    const { api } = await load();
    await expect(api("/a")).rejects.toThrow("starting up");
  });

  it("follows every page of a list", async () => {
    fetchMock
      .mockResolvedValueOnce(reply(200, { items: [1], next_cursor: "a b" }))
      .mockResolvedValueOnce(reply(200, { items: [2], next_cursor: null }));
    const { listAll } = await load();
    expect(await listAll("/problems?limit=1")).toMatchObject({ items: [1, 2] });
    expect(fetchMock.mock.calls[1][0]).toBe("/api/problems?limit=1&cursor=a%20b");
  });
});
