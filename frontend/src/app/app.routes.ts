import { Routes } from '@angular/router';

import { ShellComponent } from './layout/shell/shell.component';
import { HomePage } from './pages/home/home.page';
import { KitchenPage } from './pages/kitchen/kitchen.page';
import { MusicPage } from './pages/music/music.page';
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
      { path: 'cucina', component: KitchenPage },
      { path: 'spesa', component: ShoppingPage },
      { path: 'musica', component: MusicPage },
      { path: 'impostazioni', component: SettingsPage },
    ],
  },
  { path: '**', redirectTo: '' },
];
