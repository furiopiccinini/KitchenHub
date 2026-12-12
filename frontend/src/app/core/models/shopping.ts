export interface ShoppingList {
  id: number;
  name: string;
  created_at: string;
  updated_at: string;
  item_count: number;
  unchecked_count: number;
}

export interface ShoppingItem {
  id: number;
  list_id: number;
  display_name: string;
  normalized_name?: string | null;
  quantity?: number | null;
  unit?: string | null;
  category?: string | null;
  is_checked: boolean;
  notes?: string | null;
  created_at: string;
  updated_at: string;
}

export interface ShoppingItemWrite {
  display_name: string;
  quantity?: number | null;
  unit?: string | null;
  category?: string | null;
  notes?: string | null;
  is_checked?: boolean;
}

export interface FromRecipeResult {
  added: number;
  skipped: number;
  items: ShoppingItem[];
}
