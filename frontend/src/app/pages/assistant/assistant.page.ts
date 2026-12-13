import { Component, OnInit, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { finalize } from 'rxjs';

import { environment } from '../../../environments/environment';

interface AssistantStatus {
  local_tools: boolean;
  cloud_ai: boolean;
  alexa: boolean;
  provider: string;
  notes: string;
}

interface RecipeSuggestion {
  id: number;
  title: string;
  matched_ingredients: string[];
  missing_count: number;
}

interface ProposedAction {
  id: string;
  type: 'add_shopping_items';
  summary: string;
  payload: Record<string, unknown>;
}

interface AskResponse {
  reply: string;
  suggestions: RecipeSuggestion[];
  proposed_actions: ProposedAction[];
  used_cloud_ai: boolean;
}

@Component({
  selector: 'app-assistant-page',
  standalone: true,
  imports: [FormsModule, RouterLink],
  templateUrl: './assistant.page.html',
  styleUrl: './assistant.page.scss',
})
export class AssistantPage implements OnInit {
  private readonly http = inject(HttpClient);
  private readonly base = `${environment.apiBaseUrl}/api/v1/assistant`;

  readonly status = signal<AssistantStatus | null>(null);
  readonly reply = signal<string | null>(null);
  readonly suggestions = signal<RecipeSuggestion[]>([]);
  readonly actions = signal<ProposedAction[]>([]);
  readonly busy = signal(false);
  readonly error = signal<string | null>(null);
  readonly notice = signal<string | null>(null);

  message = 'cosa posso cucinare con uova e latte';

  ngOnInit(): void {
    this.http.get<AssistantStatus>(`${this.base}/status`).subscribe({
      next: (status) => this.status.set(status),
    });
  }

  ask(): void {
    const text = this.message.trim();
    if (!text) {
      return;
    }
    this.busy.set(true);
    this.error.set(null);
    this.notice.set(null);
    this.http
      .post<AskResponse>(`${this.base}/ask`, { message: text, ingredients: [] })
      .pipe(finalize(() => this.busy.set(false)))
      .subscribe({
        next: (response) => {
          this.reply.set(response.reply);
          this.suggestions.set(response.suggestions);
          this.actions.set(response.proposed_actions);
        },
        error: () => this.error.set('Assistente non raggiungibile'),
      });
  }

  confirm(action: ProposedAction): void {
    this.busy.set(true);
    this.error.set(null);
    this.http
      .post<{ ok: boolean; message: string }>(`${this.base}/confirm`, {
        action_id: action.id,
        action_type: action.type,
        payload: action.payload,
      })
      .pipe(finalize(() => this.busy.set(false)))
      .subscribe({
        next: (response) => {
          this.notice.set(response.message);
          this.actions.set([]);
        },
        error: () => this.error.set('Conferma non riuscita'),
      });
  }
}
