import {
  Component,
  OnDestroy,
  OnInit,
  computed,
  inject,
  signal,
} from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { finalize } from 'rxjs';

import { Recipe, RecipeSummary } from '../../core/models/recipe';
import { CookingSessionService } from '../../core/services/cooking-session.service';
import { RecipesService } from '../../core/services/recipes.service';
import { WakeLockService } from '../../core/services/wake-lock.service';

@Component({
  selector: 'app-kitchen-page',
  standalone: true,
  imports: [FormsModule, RouterLink],
  templateUrl: './kitchen.page.html',
  styleUrl: './kitchen.page.scss',
})
export class KitchenPage implements OnInit, OnDestroy {
  private readonly route = inject(ActivatedRoute);
  private readonly recipesApi = inject(RecipesService);
  private readonly wakeLock = inject(WakeLockService);
  private readonly cookingSession = inject(CookingSessionService);
  private intervalId: ReturnType<typeof setInterval> | null = null;

  readonly catalog = signal<RecipeSummary[]>([]);
  readonly recipe = signal<Recipe | null>(null);
  readonly stepIndex = signal(0);
  readonly loading = signal(false);
  readonly error = signal<string | null>(null);
  readonly remainingSeconds = signal(0);
  readonly timerRunning = signal(false);
  readonly wakeLockActive = this.wakeLock.active;
  readonly wakeLockSupported = this.wakeLock.supported;

  selectedRecipeId: number | null = null;

  readonly currentStep = computed(() => {
    const recipe = this.recipe();
    if (!recipe?.steps?.length) {
      return null;
    }
    return recipe.steps[this.stepIndex()] ?? null;
  });

  readonly progressLabel = computed(() => {
    const recipe = this.recipe();
    if (!recipe?.steps?.length) {
      return '';
    }
    return `Passo ${this.stepIndex() + 1} di ${recipe.steps.length}`;
  });

  ngOnInit(): void {
    this.recipesApi.list().subscribe({
      next: (rows) => this.catalog.set(rows),
    });

    const fromQuery = Number(this.route.snapshot.queryParamMap.get('recipe'));
    if (Number.isFinite(fromQuery) && fromQuery > 0) {
      this.selectedRecipeId = fromQuery;
      this.loadRecipe(fromQuery);
    }
  }

  ngOnDestroy(): void {
    this.clearTimer();
    void this.wakeLock.release();
  }

  loadSelected(): void {
    if (!this.selectedRecipeId) {
      return;
    }
    this.loadRecipe(this.selectedRecipeId);
  }

  clearRecipe(): void {
    this.recipe.set(null);
    this.cookingSession.setActiveRecipe(null);
    this.clearTimer();
    void this.wakeLock.release();
  }

  loadRecipe(id: number): void {
    this.loading.set(true);
    this.error.set(null);
    this.clearTimer();
    this.stepIndex.set(0);
    this.recipesApi
      .get(id)
      .pipe(finalize(() => this.loading.set(false)))
      .subscribe({
        next: (recipe) => {
          this.recipe.set(recipe);
          this.cookingSession.setActiveRecipe(recipe.id);
          this.syncTimerFromStep();
          void this.wakeLock.request();
        },
        error: () => this.error.set('Ricetta non disponibile'),
      });
  }

  prev(): void {
    if (this.stepIndex() <= 0) {
      return;
    }
    this.stepIndex.update((value) => value - 1);
    this.syncTimerFromStep();
  }

  next(): void {
    const recipe = this.recipe();
    if (!recipe || this.stepIndex() >= recipe.steps.length - 1) {
      return;
    }
    this.stepIndex.update((value) => value + 1);
    this.syncTimerFromStep();
  }

  startTimer(): void {
    if (this.remainingSeconds() <= 0) {
      return;
    }
    this.clearTimer(false);
    this.timerRunning.set(true);
    this.intervalId = setInterval(() => {
      const next = this.remainingSeconds() - 1;
      if (next <= 0) {
        this.remainingSeconds.set(0);
        this.timerRunning.set(false);
        this.clearTimer(false);
        return;
      }
      this.remainingSeconds.set(next);
    }, 1000);
  }

  pauseTimer(): void {
    this.timerRunning.set(false);
    this.clearTimer(false);
  }

  resetTimer(): void {
    this.syncTimerFromStep();
  }

  formatTime(totalSeconds: number): string {
    const minutes = Math.floor(totalSeconds / 60);
    const seconds = totalSeconds % 60;
    return `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
  }

  private syncTimerFromStep(): void {
    this.clearTimer();
    const step = this.currentStep();
    this.remainingSeconds.set(step?.timer_seconds ?? 0);
  }

  private clearTimer(resetRunning = true): void {
    if (this.intervalId) {
      clearInterval(this.intervalId);
      this.intervalId = null;
    }
    if (resetRunning) {
      this.timerRunning.set(false);
    }
  }
}
