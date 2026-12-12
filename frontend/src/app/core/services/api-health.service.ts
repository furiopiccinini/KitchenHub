import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable, timeout } from 'rxjs';

import { environment } from '../../../environments/environment';
import { HealthResponse } from '../models/health';

@Injectable({ providedIn: 'root' })
export class ApiHealthService {
  private readonly http = inject(HttpClient);

  check(): Observable<HealthResponse> {
    const url = `${environment.apiBaseUrl}${environment.healthPath}`;
    return this.http.get<HealthResponse>(url).pipe(timeout(5000));
  }
}
