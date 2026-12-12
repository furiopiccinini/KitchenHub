import { Component } from '@angular/core';

import { PlaceholderPage } from '../placeholder/placeholder.page';

@Component({
  selector: 'app-music-page',
  standalone: true,
  imports: [PlaceholderPage],
  template: `
    <app-placeholder-page
      title="Musica"
      description="Controller per radio e libreria locale. Fase successiva, dopo l'MVP cucina."
    />
  `,
})
export class MusicPage {}
