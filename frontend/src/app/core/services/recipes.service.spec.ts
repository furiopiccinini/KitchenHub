import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { RecipesService } from './recipes.service';

describe('RecipesService', () => {
  let service: RecipesService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    service = TestBed.inject(RecipesService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('lists recipes with query params', () => {
    service.list({ q: 'pasta', favorites: true }).subscribe((rows) => {
      expect(rows.length).toBe(1);
    });

    const req = httpMock.expectOne(
      (request) =>
        request.url === '/api/v1/recipes' &&
        request.params.get('q') === 'pasta' &&
        request.params.get('favorites') === 'true',
    );
    expect(req.request.method).toBe('GET');
    req.flush([
      {
        id: 1,
        title: 'Pasta',
        is_favorite: true,
        updated_at: '2026-12-12T00:00:00Z',
      },
    ]);
  });
});
