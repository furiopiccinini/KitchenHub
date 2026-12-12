import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { ShoppingService } from './shopping.service';

describe('ShoppingService', () => {
  let service: ShoppingService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    service = TestBed.inject(ShoppingService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('loads primary list then items', () => {
    service.primaryList().subscribe((list) => {
      expect(list.id).toBe(1);
    });

    const req = httpMock.expectOne('/api/v1/shopping-lists');
    req.flush([
      {
        id: 1,
        name: 'Spesa di casa',
        created_at: '2026-12-12T00:00:00Z',
        updated_at: '2026-12-12T00:00:00Z',
        item_count: 0,
        unchecked_count: 0,
      },
    ]);
  });
});
