export interface MusicStation {
  id: number;
  name: string;
  stream_url: string;
  provider: string;
  category?: string | null;
  is_favorite: boolean;
  sort_order: number;
}

export interface MusicProvider {
  id: string;
  name: string;
  available: boolean;
  notes: string;
}

export interface MusicStatus {
  is_playing: boolean;
  station: MusicStation | null;
  updated_at?: string | null;
  providers: MusicProvider[];
}
