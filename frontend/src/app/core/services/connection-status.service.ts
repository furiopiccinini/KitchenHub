import { DestroyRef, Injectable, computed, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { catchError, of, switchMap, timer } from 'rxjs';

import { ConnectionState } from '../models/health';
import { ApiHealthService } from './api-health.service';

@Injectable({ providedIn: 'root' })
export class ConnectionStatusService {
  private readonly apiHealth = inject(ApiHealthService);
  private readonly destroyRef = inject(DestroyRef);

  private readonly state = signal<ConnectionState>('checking');
  private readonly lastError = signal<string | null>(null);
  private readonly lastCheckedAt = signal<Date | null>(null);

  readonly connectionState = this.state.asReadonly();
  readonly errorMessage = this.lastError.asReadonly();
  readonly checkedAt = this.lastCheckedAt.asReadonly();
  readonly isOffline = computed(() => this.state() === 'offline');

  startPolling(intervalMs = 15000): void {
    timer(0, intervalMs)
      .pipe(
        switchMap(() =>
          this.apiHealth.check().pipe(
            catchError((err: unknown) => {
              const message =
                err instanceof Error ? err.message : 'Server KitchenHub non raggiungibile';
              this.state.set('offline');
              this.lastError.set(message);
              this.lastCheckedAt.set(new Date());
              return of(null);
            }),
          ),
        ),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe((health) => {
        if (!health) {
          return;
        }
        this.state.set('online');
        this.lastError.set(null);
        this.lastCheckedAt.set(new Date());
      });
  }

  retryNow(): void {
    this.state.set('checking');
    this.apiHealth
      .check()
      .pipe(
        catchError((err: unknown) => {
          const message =
            err instanceof Error ? err.message : 'Server KitchenHub non raggiungibile';
          this.state.set('offline');
          this.lastError.set(message);
          this.lastCheckedAt.set(new Date());
          return of(null);
        }),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe((health) => {
        if (!health) {
          return;
        }
        this.state.set('online');
        this.lastError.set(null);
        this.lastCheckedAt.set(new Date());
      });
  }
}
