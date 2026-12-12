export interface RecipeIngredient {
  id?: number;
  ingredient_id?: number | null;
  display_name: string;
  quantity?: number | null;
  unit?: string | null;
  notes?: string | null;
  sort_order: number;
}

export interface RecipeStep {
  id?: number;
  instruction: string;
  sort_order: number;
  timer_seconds?: number | null;
}

export interface RecipeSummary {
  id: number;
  title: string;
  category?: string | null;
  cuisine?: string | null;
  prep_time_minutes?: number | null;
  cook_time_minutes?: number | null;
  servings?: number | null;
  is_favorite: boolean;
  rating?: number | null;
  updated_at: string;
}

export interface Recipe extends RecipeSummary {
  description?: string | null;
  difficulty?: string | null;
  source_url?: string | null;
  source_name?: string | null;
  image_path?: string | null;
  personal_notes?: string | null;
  created_at: string;
  ingredients: RecipeIngredient[];
  steps: RecipeStep[];
}

export interface RecipeWritePayload {
  title: string;
  description?: string | null;
  servings?: number | null;
  prep_time_minutes?: number | null;
  cook_time_minutes?: number | null;
  difficulty?: string | null;
  category?: string | null;
  cuisine?: string | null;
  source_url?: string | null;
  source_name?: string | null;
  image_path?: string | null;
  rating?: number | null;
  personal_notes?: string | null;
  is_favorite: boolean;
  ingredients: RecipeIngredient[];
  steps: RecipeStep[];
}

export interface RecipeImportPreview extends RecipeWritePayload {
  warnings: string[];
}
