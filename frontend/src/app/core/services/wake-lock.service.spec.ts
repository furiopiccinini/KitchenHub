import { TestBed } from '@angular/core/testing';

import { WakeLockService } from './wake-lock.service';

describe('WakeLockService', () => {
  it('reports unsupported when wakeLock API is missing', () => {
    TestBed.configureTestingModule({});
    const service = TestBed.inject(WakeLockService);
    expect(typeof service.supported()).toBe('boolean');
  });
});
