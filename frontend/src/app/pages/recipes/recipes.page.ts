import { Component, OnInit, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { finalize } from 'rxjs';

import { RecipeSummary } from '../../core/models/recipe';
import { RecipesService } from '../../core/services/recipes.service';

@Component({
  selector: 'app-recipes-page',
  standalone: true,
  imports: [RouterLink, FormsModule],
  templateUrl: './recipes.page.html',
  styleUrl: './recipes.page.scss',
})
export class RecipesPage implements OnInit {
  private readonly recipesApi = inject(RecipesService);

  readonly recipes = signal<RecipeSummary[]>([]);
  readonly loading = signal(true);
  readonly error = signal<string | null>(null);
  query = '';
  favoritesOnly = false;

  ngOnInit(): void {
    this.reload();
  }

  reload(): void {
    this.loading.set(true);
    this.error.set(null);
    this.recipesApi
      .list({
        q: this.query.trim() || undefined,
        favorites: this.favoritesOnly || undefined,
      })
      .pipe(finalize(() => this.loading.set(false)))
      .subscribe({
        next: (rows) => this.recipes.set(rows),
        error: () => this.error.set('Impossibile caricare le ricette.'),
      });
  }

  toggleFavorite(recipe: RecipeSummary, event: Event): void {
    event.preventDefault();
    event.stopPropagation();
    this.recipesApi.setFavorite(recipe.id, !recipe.is_favorite).subscribe({
      next: (updated) => {
        this.recipes.update((rows) =>
          rows.map((row) =>
            row.id === updated.id ? { ...row, is_favorite: updated.is_favorite } : row,
          ),
        );
      },
    });
  }
}
