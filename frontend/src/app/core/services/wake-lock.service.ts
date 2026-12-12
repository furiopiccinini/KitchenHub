import { Injectable, signal } from '@angular/core';

@Injectable({ providedIn: 'root' })
export class WakeLockService {
  private sentinel: { release: () => Promise<void> } | null = null;

  readonly active = signal(false);
  readonly supported = signal(
    typeof navigator !== 'undefined' && 'wakeLock' in navigator,
  );

  async request(): Promise<boolean> {
    if (!this.supported()) {
      this.active.set(false);
      return false;
    }
    try {
      const wakeLock = (
        navigator as Navigator & {
          wakeLock: { request: (type: 'screen') => Promise<{ release: () => Promise<void> }> };
        }
      ).wakeLock;
      this.sentinel = await wakeLock.request('screen');
      this.active.set(true);
      return true;
    } catch {
      this.active.set(false);
      return false;
    }
  }

  async release(): Promise<void> {
    try {
      await this.sentinel?.release();
    } catch {
      // ignore release failures
    } finally {
      this.sentinel = null;
      this.active.set(false);
    }
  }
}
