import {
  Component,
  ElementRef,
  OnDestroy,
  OnInit,
  ViewChild,
  inject,
  signal,
} from '@angular/core';
import { FormsModule } from '@angular/forms';
import { finalize } from 'rxjs';

import { MusicStation, MusicStatus } from '../../core/models/music';
import { MusicService } from '../../core/services/music.service';

@Component({
  selector: 'app-music-page',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './music.page.html',
  styleUrl: './music.page.scss',
})
export class MusicPage implements OnInit, OnDestroy {
  private readonly musicApi = inject(MusicService);

  @ViewChild('audioEl') audioRef?: ElementRef<HTMLAudioElement>;

  readonly stations = signal<MusicStation[]>([]);
  readonly status = signal<MusicStatus | null>(null);
  readonly loading = signal(true);
  readonly error = signal<string | null>(null);
  readonly localPlaying = signal(false);

  customName = '';
  customUrl = '';

  ngOnInit(): void {
    this.reload();
  }

  ngOnDestroy(): void {
    this.stopLocalAudio();
  }

  reload(): void {
    this.loading.set(true);
    this.error.set(null);
    this.musicApi
      .stations()
      .pipe(finalize(() => this.loading.set(false)))
      .subscribe({
        next: (stations) => {
          this.stations.set(stations);
          this.refreshStatus();
        },
        error: () => this.error.set('Musica non raggiungibile'),
      });
  }

  refreshStatus(): void {
    this.musicApi.status().subscribe({
      next: (status) => {
        this.status.set(status);
        if (status.is_playing && status.station) {
          void this.playLocal(status.station.stream_url);
        } else {
          this.stopLocalAudio();
        }
      },
    });
  }

  playStation(station: MusicStation): void {
    this.error.set(null);
    this.musicApi.play(station.id).subscribe({
      next: (status) => {
        this.status.set(status);
        if (status.station) {
          void this.playLocal(status.station.stream_url);
        }
      },
      error: () => this.error.set('Riproduzione non avviata'),
    });
  }

  togglePlay(): void {
    const current = this.status();
    if (current?.is_playing) {
      this.musicApi.pause().subscribe({
        next: (status) => {
          this.status.set(status);
          this.stopLocalAudio();
        },
      });
      return;
    }
    this.musicApi.play(current?.station?.id).subscribe({
      next: (status) => {
        this.status.set(status);
        if (status.station) {
          void this.playLocal(status.station.stream_url);
        }
      },
    });
  }

  next(): void {
    this.musicApi.next().subscribe({
      next: (status) => {
        this.status.set(status);
        if (status.station) {
          void this.playLocal(status.station.stream_url);
        }
      },
    });
  }

  addCustom(): void {
    const name = this.customName.trim();
    const url = this.customUrl.trim();
    if (!name || !url) {
      this.error.set('Nome e URL stream sono obbligatori');
      return;
    }
    this.musicApi.addStation({ name, stream_url: url, category: 'Personalizzata' }).subscribe({
      next: (station) => {
        this.stations.update((rows) => [...rows, station]);
        this.customName = '';
        this.customUrl = '';
        this.playStation(station);
      },
      error: () => this.error.set('Impossibile aggiungere lo stream'),
    });
  }

  private async playLocal(url: string): Promise<void> {
    const audio = this.audioRef?.nativeElement;
    if (!audio) {
      return;
    }
    if (audio.src !== url) {
      audio.src = url;
    }
    try {
      await audio.play();
      this.localPlaying.set(true);
    } catch {
      this.localPlaying.set(false);
      this.error.set(
        'Il browser ha bloccato l’audio. Tocca Play di nuovo dopo un’interazione utente.',
      );
    }
  }

  private stopLocalAudio(): void {
    const audio = this.audioRef?.nativeElement;
    if (!audio) {
      this.localPlaying.set(false);
      return;
    }
    audio.pause();
    this.localPlaying.set(false);
  }
}
