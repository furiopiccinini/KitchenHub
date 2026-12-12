import { Component } from '@angular/core';

import { PlaceholderPage } from '../placeholder/placeholder.page';

@Component({
  selector: 'app-settings-page',
  standalone: true,
  imports: [PlaceholderPage],
  template: `
    <app-placeholder-page
      title="Impostazioni"
      description="Collegamento al server, tablet e preferenze. Per ora apri KitchenHub con Firefox sul Fire."
    />
  `,
})
export class SettingsPage {}
