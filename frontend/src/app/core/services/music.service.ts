import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../../environments/environment';
import { MusicProvider, MusicStation, MusicStatus } from '../models/music';

@Injectable({ providedIn: 'root' })
export class MusicService {
  private readonly http = inject(HttpClient);
  private readonly base = `${environment.apiBaseUrl}/api/v1/music`;

  status(): Observable<MusicStatus> {
    return this.http.get<MusicStatus>(`${this.base}/status`);
  }

  providers(): Observable<MusicProvider[]> {
    return this.http.get<MusicProvider[]>(`${this.base}/providers`);
  }

  stations(): Observable<MusicStation[]> {
    return this.http.get<MusicStation[]>(`${this.base}/stations`);
  }

  addStation(payload: {
    name: string;
    stream_url: string;
    category?: string;
  }): Observable<MusicStation> {
    return this.http.post<MusicStation>(`${this.base}/stations`, payload);
  }

  play(stationId?: number): Observable<MusicStatus> {
    return this.http.post<MusicStatus>(`${this.base}/play`, {
      station_id: stationId ?? null,
    });
  }

  pause(): Observable<MusicStatus> {
    return this.http.post<MusicStatus>(`${this.base}/pause`, {});
  }

  next(): Observable<MusicStatus> {
    return this.http.post<MusicStatus>(`${this.base}/next`, {});
  }
}
