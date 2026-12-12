import { Injectable, signal } from '@angular/core';

const STORAGE_KEY = 'kitchenhub.cookingRecipeId';

@Injectable({ providedIn: 'root' })
export class CookingSessionService {
  readonly activeRecipeId = signal<number | null>(this.read());

  setActiveRecipe(recipeId: number | null): void {
    this.activeRecipeId.set(recipeId);
    try {
      if (recipeId == null) {
        localStorage.removeItem(STORAGE_KEY);
      } else {
        localStorage.setItem(STORAGE_KEY, String(recipeId));
      }
    } catch {
      // private mode / blocked storage
    }
  }

  private read(): number | null {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      const value = raw ? Number(raw) : NaN;
      return Number.isFinite(value) && value > 0 ? value : null;
    } catch {
      return null;
    }
  }
}
