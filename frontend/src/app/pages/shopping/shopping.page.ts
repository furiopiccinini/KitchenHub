import { Component } from '@angular/core';

import { PlaceholderPage } from '../placeholder/placeholder.page';

@Component({
  selector: 'app-shopping-page',
  standalone: true,
  imports: [PlaceholderPage],
  template: `
    <app-placeholder-page
      title="Lista della spesa"
      description="Aggiungi, spunta e sincronizza la spesa da più dispositivi. In arrivo dopo il ricettario."
    />
  `,
})
export class ShoppingPage {}
