import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable, map, switchMap } from 'rxjs';

import { environment } from '../../../environments/environment';
import {
  FromRecipeResult,
  ShoppingItem,
  ShoppingItemWrite,
  ShoppingList,
} from '../models/shopping';

@Injectable({ providedIn: 'root' })
export class ShoppingService {
  private readonly http = inject(HttpClient);
  private readonly base = `${environment.apiBaseUrl}/api/v1`;

  listLists(): Observable<ShoppingList[]> {
    return this.http.get<ShoppingList[]>(`${this.base}/shopping-lists`);
  }

  /** Ensures default list exists and returns the first one. */
  primaryList(): Observable<ShoppingList> {
    return this.listLists().pipe(
      map((lists) => {
        if (!lists.length) {
          throw new Error('Nessuna lista spesa');
        }
        return lists[0];
      }),
    );
  }

  listItems(listId: number): Observable<ShoppingItem[]> {
    return this.http.get<ShoppingItem[]>(`${this.base}/shopping-lists/${listId}/items`);
  }

  addItem(listId: number, payload: ShoppingItemWrite): Observable<ShoppingItem> {
    return this.http.post<ShoppingItem>(`${this.base}/shopping-lists/${listId}/items`, payload);
  }

  updateItem(
    itemId: number,
    payload: Partial<ShoppingItemWrite> & { is_checked?: boolean },
  ): Observable<ShoppingItem> {
    return this.http.patch<ShoppingItem>(`${this.base}/shopping-items/${itemId}`, payload);
  }

  deleteItem(itemId: number): Observable<void> {
    return this.http.delete<void>(`${this.base}/shopping-items/${itemId}`);
  }

  addFromRecipe(listId: number, recipeId: number): Observable<FromRecipeResult> {
    return this.http.post<FromRecipeResult>(
      `${this.base}/shopping-lists/${listId}/from-recipe/${recipeId}`,
      {},
    );
  }

  addRecipeToPrimaryList(recipeId: number): Observable<FromRecipeResult> {
    return this.primaryList().pipe(
      switchMap((list) => this.addFromRecipe(list.id, recipeId)),
    );
  }
}
