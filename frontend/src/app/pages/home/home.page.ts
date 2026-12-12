import { DatePipe } from '@angular/common';
import {
  Component,
  OnDestroy,
  OnInit,
  computed,
  inject,
  signal,
} from '@angular/core';
import { RouterLink } from '@angular/router';

import { RecipeSummary } from '../../core/models/recipe';
import { ShoppingList } from '../../core/models/shopping';
import { ConnectionStatusService } from '../../core/services/connection-status.service';
import { CookingSessionService } from '../../core/services/cooking-session.service';
import { RecipesService } from '../../core/services/recipes.service';
import { ShoppingService } from '../../core/services/shopping.service';

@Component({
  selector: 'app-home-page',
  standalone: true,
  imports: [RouterLink, DatePipe],
  templateUrl: './home.page.html',
  styleUrl: './home.page.scss',
})
export class HomePage implements OnInit, OnDestroy {
  private readonly connection = inject(ConnectionStatusService);
  private readonly recipesApi = inject(RecipesService);
  private readonly shoppingApi = inject(ShoppingService);
  private readonly cookingSession = inject(CookingSessionService);
  private clockId: ReturnType<typeof setInterval> | null = null;

  readonly now = signal(new Date());
  readonly shopping = signal<ShoppingList | null>(null);
  readonly favorites = signal<RecipeSummary[]>([]);
  readonly cookingRecipe = signal<RecipeSummary | null>(null);
  readonly isOffline = this.connection.isOffline;

  readonly statusLabel = computed(() => {
    switch (this.connection.connectionState()) {
      case 'online':
        return 'Server collegato';
      case 'offline':
        return 'Server non raggiungibile';
      default:
        return 'Verifica collegamento…';
    }
  });

  readonly shoppingHint = computed(() => {
    const list = this.shopping();
    if (!list) {
      return 'Apri la lista della spesa';
    }
    if (list.unchecked_count === 0) {
      return 'Niente da comprare';
    }
    return `${list.unchecked_count} da comprare`;
  });

  readonly shortcuts = [
    { path: '/ricette', label: 'Ricette', hint: 'Consulta e gestisci' },
    { path: '/cucina', label: 'Cucina', hint: 'Passo dopo passo' },
    { path: '/spesa', label: 'Spesa', hint: 'Lista condivisa' },
    { path: '/musica', label: 'Musica', hint: 'Radio e stream' },
  ] as const;

  ngOnInit(): void {
    this.clockId = setInterval(() => this.now.set(new Date()), 15000);
    this.shoppingApi.primaryList().subscribe({
      next: (list) => this.shopping.set(list),
    });
    this.recipesApi.list({ favorites: true }).subscribe({
      next: (rows) => this.favorites.set(rows.slice(0, 3)),
    });

    const cookingId = this.cookingSession.activeRecipeId();
    if (cookingId) {
      this.recipesApi.list().subscribe({
        next: (rows) => {
          const match = rows.find((row) => row.id === cookingId) ?? null;
          this.cookingRecipe.set(match);
        },
      });
    }
  }

  ngOnDestroy(): void {
    if (this.clockId) {
      clearInterval(this.clockId);
    }
  }
}
