import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../../environments/environment';
import {
  Recipe,
  RecipeImportPreview,
  RecipeSummary,
  RecipeWritePayload,
} from '../models/recipe';

@Injectable({ providedIn: 'root' })
export class RecipesService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = `${environment.apiBaseUrl}/api/v1/recipes`;

  list(options?: {
    q?: string;
    category?: string;
    favorites?: boolean;
  }): Observable<RecipeSummary[]> {
    let params = new HttpParams();
    if (options?.q) {
      params = params.set('q', options.q);
    }
    if (options?.category) {
      params = params.set('category', options.category);
    }
    if (options?.favorites) {
      params = params.set('favorites', 'true');
    }
    return this.http.get<RecipeSummary[]>(this.baseUrl, { params });
  }

  get(id: number): Observable<Recipe> {
    return this.http.get<Recipe>(`${this.baseUrl}/${id}`);
  }

  create(payload: RecipeWritePayload): Observable<Recipe> {
    return this.http.post<Recipe>(this.baseUrl, payload);
  }

  update(id: number, payload: RecipeWritePayload): Observable<Recipe> {
    return this.http.put<Recipe>(`${this.baseUrl}/${id}`, payload);
  }

  delete(id: number): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}/${id}`);
  }

  duplicate(id: number): Observable<Recipe> {
    return this.http.post<Recipe>(`${this.baseUrl}/${id}/duplicate`, {});
  }

  setFavorite(id: number, isFavorite: boolean): Observable<Recipe> {
    return this.http.patch<Recipe>(`${this.baseUrl}/${id}/favorite`, {
      is_favorite: isFavorite,
    });
  }

  importUrl(url: string): Observable<RecipeImportPreview> {
    return this.http.post<RecipeImportPreview>(`${this.baseUrl}/import-url`, { url });
  }
}
