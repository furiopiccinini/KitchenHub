import { Component, OnDestroy, OnInit, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Subscription, finalize, switchMap, timer } from 'rxjs';

import { ShoppingItem, ShoppingList } from '../../core/models/shopping';
import { ShoppingService } from '../../core/services/shopping.service';

@Component({
  selector: 'app-shopping-page',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './shopping.page.html',
  styleUrl: './shopping.page.scss',
})
export class ShoppingPage implements OnInit, OnDestroy {
  private readonly shoppingApi = inject(ShoppingService);
  private pollSub: Subscription | null = null;

  readonly list = signal<ShoppingList | null>(null);
  readonly items = signal<ShoppingItem[]>([]);
  readonly loading = signal(true);
  readonly error = signal<string | null>(null);
  readonly message = signal<string | null>(null);

  newName = '';
  newQty: number | null = null;
  newUnit = '';

  ngOnInit(): void {
    this.reload(true);
    this.pollSub = timer(8000, 8000)
      .pipe(switchMap(() => this.shoppingApi.primaryList()))
      .subscribe({
        next: (list) => {
          this.list.set(list);
          this.shoppingApi.listItems(list.id).subscribe({
            next: (items) => this.items.set(items),
          });
        },
      });
  }

  ngOnDestroy(): void {
    this.pollSub?.unsubscribe();
  }

  reload(showSpinner = false): void {
    if (showSpinner) {
      this.loading.set(true);
    }
    this.error.set(null);
    this.shoppingApi
      .primaryList()
      .pipe(
        switchMap((list) => {
          this.list.set(list);
          return this.shoppingApi.listItems(list.id);
        }),
        finalize(() => this.loading.set(false)),
      )
      .subscribe({
        next: (items) => this.items.set(items),
        error: () => this.error.set('Lista spesa non raggiungibile'),
      });
  }

  addItem(): void {
    const list = this.list();
    const name = this.newName.trim();
    if (!list || !name) {
      return;
    }
    this.shoppingApi
      .addItem(list.id, {
        display_name: name,
        quantity: this.newQty,
        unit: this.newUnit.trim() || null,
      })
      .subscribe({
        next: (item) => {
          this.items.update((rows) => [...rows, item]);
          this.newName = '';
          this.newQty = null;
          this.newUnit = '';
          this.message.set(null);
        },
        error: () => this.error.set('Aggiunta non riuscita'),
      });
  }

  toggle(item: ShoppingItem): void {
    this.shoppingApi.updateItem(item.id, { is_checked: !item.is_checked }).subscribe({
      next: (updated) => {
        this.items.update((rows) =>
          rows.map((row) => (row.id === updated.id ? updated : row)),
        );
      },
    });
  }

  remove(item: ShoppingItem): void {
    this.shoppingApi.deleteItem(item.id).subscribe({
      next: () => {
        this.items.update((rows) => rows.filter((row) => row.id !== item.id));
      },
    });
  }

  clearChecked(): void {
    const checked = this.items().filter((item) => item.is_checked);
    checked.forEach((item) => this.remove(item));
  }
}
