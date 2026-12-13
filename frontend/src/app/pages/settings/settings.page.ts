import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

@Component({
  selector: 'app-settings-page',
  standalone: true,
  imports: [RouterLink],
  template: `
    <section class="settings">
      <h1>Impostazioni</h1>
      <p class="lead">
        KitchenHub resta utile senza cloud. Apri Firefox sul Fire e usa la stessa Wi‑Fi dell’iMac.
      </p>
      <a class="card" routerLink="/assistente">
        <strong>Assistente locale</strong>
        <span>Suggerimenti ricette e azioni spesa con conferma</span>
      </a>
      <ul>
        <li>Backend: FastAPI su porta 8000</li>
        <li>Backup: <code>./infrastructure/backup/backup-db.sh</code></li>
        <li>Alexa / AI cloud: opzionali, disabilitati di default</li>
      </ul>
    </section>
  `,
  styles: [
    `
      .settings {
        display: grid;
        gap: 1rem;
        max-width: 36rem;
      }
      h1 {
        margin: 0;
        font-family: var(--kh-font-display);
        font-size: clamp(1.8rem, 5vw, 2.3rem);
      }
      .lead,
      ul {
        color: var(--kh-muted);
      }
      .card {
        display: grid;
        gap: 0.25rem;
        padding: 1rem 1.1rem;
        border-radius: 0.95rem;
        background: var(--kh-accent-soft);
        color: inherit;
        text-decoration: none;
        min-height: 64px;
      }
      code {
        font-size: 0.9rem;
      }
    `,
  ],
})
export class SettingsPage {}
