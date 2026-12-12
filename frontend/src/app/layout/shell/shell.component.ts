import { Component, inject, OnInit } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';

import { ConnectionStatusService } from '../../core/services/connection-status.service';

@Component({
  selector: 'app-shell',
  standalone: true,
  imports: [RouterOutlet, RouterLink, RouterLinkActive],
  templateUrl: './shell.component.html',
  styleUrl: './shell.component.scss',
})
export class ShellComponent implements OnInit {
  private readonly connection = inject(ConnectionStatusService);

  readonly isOffline = this.connection.isOffline;
  readonly errorMessage = this.connection.errorMessage;

  readonly navItems = [
    { path: '/', label: 'Home', exact: true },
    { path: '/ricette', label: 'Ricette', exact: false },
    { path: '/cucina', label: 'Cucina', exact: false },
    { path: '/spesa', label: 'Spesa', exact: false },
    { path: '/musica', label: 'Musica', exact: false },
    { path: '/impostazioni', label: 'Impostazioni', exact: false },
  ] as const;

  ngOnInit(): void {
    this.connection.startPolling();
  }

  retry(): void {
    this.connection.retryNow();
  }
}
