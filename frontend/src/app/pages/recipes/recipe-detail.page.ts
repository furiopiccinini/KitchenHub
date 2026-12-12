import { Component, OnInit, inject, signal } from '@angular/core';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { finalize } from 'rxjs';

import { Recipe } from '../../core/models/recipe';
import { RecipesService } from '../../core/services/recipes.service';
import { ShoppingService } from '../../core/services/shopping.service';

@Component({
  selector: 'app-recipe-detail-page',
  standalone: true,
  imports: [RouterLink],
  templateUrl: './recipe-detail.page.html',
  styleUrl: './recipe-detail.page.scss',
})
export class RecipeDetailPage implements OnInit {
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly recipesApi = inject(RecipesService);
  private readonly shoppingApi = inject(ShoppingService);

  readonly recipe = signal<Recipe | null>(null);
  readonly loading = signal(true);
  readonly error = signal<string | null>(null);
  readonly notice = signal<string | null>(null);

  ngOnInit(): void {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    if (!Number.isFinite(id)) {
      this.error.set('Ricetta non valida');
      this.loading.set(false);
      return;
    }
    this.recipesApi
      .get(id)
      .pipe(finalize(() => this.loading.set(false)))
      .subscribe({
        next: (recipe) => this.recipe.set(recipe),
        error: () => this.error.set('Ricetta non trovata'),
      });
  }

  toggleFavorite(): void {
    const current = this.recipe();
    if (!current) {
      return;
    }
    this.recipesApi.setFavorite(current.id, !current.is_favorite).subscribe({
      next: (updated) => this.recipe.set(updated),
    });
  }

  duplicate(): void {
    const current = this.recipe();
    if (!current) {
      return;
    }
    this.recipesApi.duplicate(current.id).subscribe({
      next: (copy) => void this.router.navigate(['/ricette', copy.id]),
    });
  }

  addToShopping(): void {
    const current = this.recipe();
    if (!current) {
      return;
    }
    this.notice.set(null);
    this.shoppingApi.addRecipeToPrimaryList(current.id).subscribe({
      next: (result) => {
        this.notice.set(
          `Spesa aggiornata: +${result.added} ingredienti` +
            (result.skipped ? `, ${result.skipped} già presenti` : ''),
        );
      },
      error: () => this.notice.set('Impossibile aggiornare la lista della spesa'),
    });
  }

  remove(): void {
    const current = this.recipe();
    if (!current) {
      return;
    }
    if (!confirm(`Eliminare “${current.title}”?`)) {
      return;
    }
    this.recipesApi.delete(current.id).subscribe({
      next: () => void this.router.navigate(['/ricette']),
    });
  }
}
