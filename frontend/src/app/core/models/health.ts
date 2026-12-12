export interface HealthResponse {
  status: string;
  app: string;
  env: string;
  database: string;
}

export type ConnectionState = 'online' | 'offline' | 'checking';
