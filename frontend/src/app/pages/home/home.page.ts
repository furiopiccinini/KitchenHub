import { DatePipe } from '@angular/common';
import { Component, computed, inject } from '@angular/core';
import { RouterLink } from '@angular/router';

import { ConnectionStatusService } from '../../core/services/connection-status.service';

@Component({
  selector: 'app-home-page',
  standalone: true,
  imports: [RouterLink, DatePipe],
  templateUrl: './home.page.html',
  styleUrl: './home.page.scss',
})
export class HomePage {
  private readonly connection = inject(ConnectionStatusService);

  readonly now = new Date();
  readonly connectionState = this.connection.connectionState;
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

  readonly shortcuts = [
    { path: '/ricette', label: 'Ricette', hint: 'Consulta e gestisci' },
    { path: '/cucina', label: 'Cucina', hint: 'Passo dopo passo' },
    { path: '/spesa', label: 'Spesa', hint: 'Lista condivisa' },
    { path: '/musica', label: 'Musica', hint: 'In arrivo' },
  ] as const;
}
