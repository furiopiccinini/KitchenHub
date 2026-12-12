import { Component } from '@angular/core';

import { PlaceholderPage } from '../placeholder/placeholder.page';

@Component({
  selector: 'app-kitchen-page',
  standalone: true,
  imports: [PlaceholderPage],
  template: `
    <app-placeholder-page
      title="Modalità cucina"
      description="Istruzioni a schermo intero, un passo alla volta e timer. Arriva con le ricette."
    />
  `,
})
export class KitchenPage {}
