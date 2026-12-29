import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach, vi } from "vitest";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  localStorage.clear();
});

// Browser features jsdom does not have. Everything counts as on screen, and motion is off.
class OnScreen implements IntersectionObserver {
  root = null;
  rootMargin = "";
  scrollMargin = "";
  thresholds = [];
  constructor(private tell: IntersectionObserverCallback) {}
  observe(target: Element) {
    // Later, as in a browser: callers use what observe() returned inside the callback.
    queueMicrotask(() =>
      this.tell([{ isIntersecting: true, intersectionRatio: 1, target } as IntersectionObserverEntry], this),
    );
  }
  unobserve() {}
  disconnect() {}
  takeRecords() {
    return [];
  }
}
window.IntersectionObserver = OnScreen;
window.matchMedia = (media) =>
  ({ media, matches: media.includes("reduce"), addEventListener() {}, removeEventListener() {} }) as unknown as MediaQueryList;
