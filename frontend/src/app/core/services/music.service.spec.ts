import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { MusicService } from './music.service';

describe('MusicService', () => {
  let service: MusicService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    service = TestBed.inject(MusicService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('loads stations', () => {
    service.stations().subscribe((rows) => {
      expect(rows.length).toBe(1);
    });
    const req = httpMock.expectOne('/api/v1/music/stations');
    expect(req.request.method).toBe('GET');
    req.flush([
      {
        id: 1,
        name: 'Test Radio',
        stream_url: 'https://example.com/stream.mp3',
        provider: 'stream',
        is_favorite: false,
        sort_order: 0,
      },
    ]);
  });
});
