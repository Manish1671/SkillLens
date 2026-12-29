"use client";

import { useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";

import { api, ApiError, cached, remember } from "@/lib/api";
import { loginHref } from "@/lib/safe-next";

export type DataState<T> = {
  data: T | undefined;
  error: string | null;
  reload: () => Promise<void>;
  setData: (value: T) => void;
};

/** Load a path. Shows the last copy at once when there is one, then refreshes it. */
export function useData<T>(
  path: string,
  options: {
    /** Do not send a signed-out visitor to the sign-in page. */
    optional?: boolean;
    /** Never show an earlier copy first. For pages that keep their own state from the data. */
    fresh?: boolean;
    load?: (path: string) => Promise<unknown>;
  } = {},
): DataState<T> {
  const router = useRouter();
  const { optional = false, fresh = false, load = api } = options;
  const [state, setState] = useState<{ path: string; data?: T; error: string | null }>({
    path,
    error: null,
  });
  const latest = useRef(path);

  const reload = useCallback(async () => {
    latest.current = path;
    try {
      const data = (await load(path)) as T;
      remember(path, data);
      if (latest.current === path) setState({ path, data, error: null });
    } catch (cause) {
      if (latest.current !== path) return;
      if (cause instanceof ApiError && cause.status === 401) {
        if (!optional) router.replace(loginHref(window.location.pathname));
        return;
      }
      const error = cause instanceof Error ? cause.message : "Something went wrong.";
      setState((current) => ({ path, data: current.data, error }));
    }
  }, [path, optional, load, router]);

  useEffect(() => {
    setState({ path, data: fresh ? undefined : cached<T>(path), error: null });
    void reload();
  }, [path, fresh, reload]);

  const setData = useCallback(
    (data: T) => {
      remember(path, data);
      setState({ path, data, error: null });
    },
    [path],
  );

  return {
    data: state.path === path ? state.data : undefined,
    error: state.path === path ? state.error : null,
    reload,
    setData,
  };
}

/** Run a save, tracking whether it is busy and what went wrong. */
export function useAction() {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const run = useCallback(
    async (work: () => Promise<void>): Promise<boolean> => {
      setBusy(true);
      setError(null);
      try {
        await work();
        return true;
      } catch (cause) {
        if (cause instanceof ApiError && cause.status === 401) {
          router.push(loginHref(window.location.pathname));
        }
        setError(cause instanceof Error ? cause.message : "Something went wrong.");
        return false;
      } finally {
        setBusy(false);
      }
    },
    [router],
  );
  return { busy, error, run, setError };
}
