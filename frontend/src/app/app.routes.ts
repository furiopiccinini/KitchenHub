import { Routes } from '@angular/router';

import { AssistantPage } from './pages/assistant/assistant.page';
import { ShellComponent } from './layout/shell/shell.component';
import { HomePage } from './pages/home/home.page';
import { KitchenPage } from './pages/kitchen/kitchen.page';
import { MusicPage } from './pages/music/music.page';
import { RecipeDetailPage } from './pages/recipes/recipe-detail.page';
import { RecipeFormPage } from './pages/recipes/recipe-form.page';
import { RecipesPage } from './pages/recipes/recipes.page';
import { SettingsPage } from './pages/settings/settings.page';
import { ShoppingPage } from './pages/shopping/shopping.page';

export const routes: Routes = [
  {
    path: '',
    component: ShellComponent,
    children: [
      { path: '', component: HomePage },
      { path: 'ricette', component: RecipesPage },
      { path: 'ricette/nuova', component: RecipeFormPage },
      { path: 'ricette/importa', component: RecipeFormPage },
      { path: 'ricette/:id/modifica', component: RecipeFormPage },
      { path: 'ricette/:id', component: RecipeDetailPage },
      { path: 'cucina', component: KitchenPage },
      { path: 'spesa', component: ShoppingPage },
      { path: 'musica', component: MusicPage },
      { path: 'assistente', component: AssistantPage },
      { path: 'impostazioni', component: SettingsPage },
    ],
  },
  { path: '**', redirectTo: '' },
];
