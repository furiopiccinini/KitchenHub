import { Component } from '@angular/core';

import { PlaceholderPage } from '../placeholder/placeholder.page';

@Component({
  selector: 'app-recipes-page',
  standalone: true,
  imports: [PlaceholderPage],
  template: `
    <app-placeholder-page
      title="Ricette"
      description="Qui arriverà il ricettario: crea, cerca e importa ricette. Disponibile dal prossimo incremento."
    />
  `,
})
export class RecipesPage {}
