import { Component, OnInit, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { finalize } from 'rxjs';

import {
  RecipeIngredient,
  RecipeStep,
  RecipeWritePayload,
} from '../../core/models/recipe';
import { RecipesService } from '../../core/services/recipes.service';

@Component({
  selector: 'app-recipe-form-page',
  standalone: true,
  imports: [FormsModule, RouterLink],
  templateUrl: './recipe-form.page.html',
  styleUrl: './recipe-form.page.scss',
})
export class RecipeFormPage implements OnInit {
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly recipesApi = inject(RecipesService);

  readonly mode = signal<'create' | 'edit' | 'import'>('create');
  readonly recipeId = signal<number | null>(null);
  readonly loading = signal(false);
  readonly saving = signal(false);
  readonly error = signal<string | null>(null);
  readonly warnings = signal<string[]>([]);

  importUrlValue = '';
  form: RecipeWritePayload = this.emptyForm();

  ngOnInit(): void {
    const path = this.route.snapshot.routeConfig?.path ?? '';
    if (path === 'importa') {
      this.mode.set('import');
      return;
    }
    if (path === ':id/modifica') {
      this.mode.set('edit');
      const id = Number(this.route.snapshot.paramMap.get('id'));
      this.recipeId.set(id);
      this.loading.set(true);
      this.recipesApi
        .get(id)
        .pipe(finalize(() => this.loading.set(false)))
        .subscribe({
          next: (recipe) => {
            this.form = {
              title: recipe.title,
              description: recipe.description,
              servings: recipe.servings,
              prep_time_minutes: recipe.prep_time_minutes,
              cook_time_minutes: recipe.cook_time_minutes,
              difficulty: recipe.difficulty,
              category: recipe.category,
              cuisine: recipe.cuisine,
              source_url: recipe.source_url,
              source_name: recipe.source_name,
              image_path: recipe.image_path,
              rating: recipe.rating,
              personal_notes: recipe.personal_notes,
              is_favorite: recipe.is_favorite,
              ingredients: recipe.ingredients.map((item, index) => ({
                display_name: item.display_name,
                quantity: item.quantity,
                unit: item.unit,
                notes: item.notes,
                sort_order: item.sort_order ?? index,
              })),
              steps: recipe.steps.map((step, index) => ({
                instruction: step.instruction,
                sort_order: step.sort_order ?? index,
                timer_seconds: step.timer_seconds,
              })),
            };
          },
          error: () => this.error.set('Impossibile caricare la ricetta'),
        });
    }
  }

  emptyForm(): RecipeWritePayload {
    return {
      title: '',
      description: '',
      servings: 4,
      prep_time_minutes: null,
      cook_time_minutes: null,
      difficulty: 'facile',
      category: '',
      cuisine: '',
      source_url: '',
      source_name: '',
      image_path: null,
      rating: null,
      personal_notes: '',
      is_favorite: false,
      ingredients: [{ display_name: '', quantity: null, unit: '', notes: '', sort_order: 0 }],
      steps: [{ instruction: '', sort_order: 0, timer_seconds: null }],
    };
  }

  addIngredient(): void {
    this.form.ingredients.push({
      display_name: '',
      quantity: null,
      unit: '',
      notes: '',
      sort_order: this.form.ingredients.length,
    });
  }

  removeIngredient(index: number): void {
    this.form.ingredients.splice(index, 1);
  }

  addStep(): void {
    this.form.steps.push({
      instruction: '',
      sort_order: this.form.steps.length,
      timer_seconds: null,
    });
  }

  removeStep(index: number): void {
    this.form.steps.splice(index, 1);
  }

  runImport(): void {
    const url = this.importUrlValue.trim();
    if (!url) {
      this.error.set('Inserisci un URL');
      return;
    }
    this.loading.set(true);
    this.error.set(null);
    this.warnings.set([]);
    this.recipesApi
      .importUrl(url)
      .pipe(finalize(() => this.loading.set(false)))
      .subscribe({
        next: (preview) => {
          const { warnings, ...rest } = preview;
          this.form = {
            ...this.emptyForm(),
            ...rest,
            ingredients:
              rest.ingredients.length > 0
                ? rest.ingredients
                : this.emptyForm().ingredients,
            steps: rest.steps.length > 0 ? rest.steps : this.emptyForm().steps,
          };
          this.warnings.set(warnings ?? []);
          this.mode.set('create');
        },
        error: (err) => {
          const detail = err?.error?.detail;
          this.error.set(
            typeof detail === 'string'
              ? detail
              : 'Importazione non riuscita. Prova inserimento manuale.',
          );
        },
      });
  }

  save(): void {
    if (!this.form.title.trim()) {
      this.error.set('Il titolo è obbligatorio');
      return;
    }
    const payload = this.normalizePayload(this.form);
    this.saving.set(true);
    this.error.set(null);
    const request$ =
      this.mode() === 'edit' && this.recipeId()
        ? this.recipesApi.update(this.recipeId()!, payload)
        : this.recipesApi.create(payload);

    request$.pipe(finalize(() => this.saving.set(false))).subscribe({
      next: (recipe) => void this.router.navigate(['/ricette', recipe.id]),
      error: () => this.error.set('Salvataggio non riuscito'),
    });
  }

  private normalizePayload(form: RecipeWritePayload): RecipeWritePayload {
    const ingredients: RecipeIngredient[] = form.ingredients
      .filter((item) => item.display_name.trim())
      .map((item, index) => ({
        display_name: item.display_name.trim(),
        quantity: item.quantity === null || item.quantity === ('' as never) ? null : Number(item.quantity),
        unit: item.unit?.toString().trim() || null,
        notes: item.notes?.toString().trim() || null,
        sort_order: index,
      }));
    const steps: RecipeStep[] = form.steps
      .filter((step) => step.instruction.trim())
      .map((step, index) => ({
        instruction: step.instruction.trim(),
        sort_order: index,
        timer_seconds:
          step.timer_seconds === null || step.timer_seconds === ('' as never)
            ? null
            : Number(step.timer_seconds),
      }));

    return {
      ...form,
      title: form.title.trim(),
      description: form.description?.toString().trim() || null,
      category: form.category?.toString().trim() || null,
      cuisine: form.cuisine?.toString().trim() || null,
      difficulty: form.difficulty?.toString().trim() || null,
      source_url: form.source_url?.toString().trim() || null,
      source_name: form.source_name?.toString().trim() || null,
      personal_notes: form.personal_notes?.toString().trim() || null,
      servings: form.servings ? Number(form.servings) : null,
      prep_time_minutes:
        form.prep_time_minutes === null || form.prep_time_minutes === ('' as never)
          ? null
          : Number(form.prep_time_minutes),
      cook_time_minutes:
        form.cook_time_minutes === null || form.cook_time_minutes === ('' as never)
          ? null
          : Number(form.cook_time_minutes),
      ingredients,
      steps,
    };
  }
}
