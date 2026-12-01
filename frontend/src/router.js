import { createRouter, createWebHashHistory } from 'vue-router';

export default createRouter({
  history: createWebHashHistory(),
  scrollBehavior: (_, __, saved) => saved || { top: 0 },
  routes: [
    { path: '/', name: 'home', component: () => import('./pages/HomePage.vue') },
    { path: '/catalog', name: 'catalog', component: () => import('./pages/CatalogPage.vue') },
    { path: '/request/:id(\\d+)', name: 'listing', component: () => import('./pages/ListingPage.vue') },
    { path: '/new', name: 'new', component: () => import('./pages/EditorPage.vue') },
    { path: '/edit/:id(\\d+)', name: 'edit', component: () => import('./pages/EditorPage.vue') },
    { path: '/profile', name: 'profile', component: () => import('./pages/ProfilePage.vue') },
    { path: '/favorites', name: 'favorites', component: () => import('./pages/FavoritesPage.vue') },
    { path: '/user/:id(\\d+)', name: 'public-profile', component: () => import('./pages/PublicProfilePage.vue') },
    { path: '/how', name: 'how', component: () => import('./pages/GuidePage.vue') },
    { path: '/messages/:id(\\d+)?', name: 'messages', component: () => import('./pages/MessagesPage.vue') },
    { path: '/support', name: 'support', component: () => import('./pages/SupportPage.vue') },
    { path: '/support/:id(\\d+)', name: 'ticket', component: () => import('./pages/TicketPage.vue') },
    { path: '/admin', name: 'admin', component: () => import('./pages/AdminPage.vue') },
    { path: '/admin/ticket/:id(\\d+)', name: 'admin-ticket', component: () => import('./pages/TicketPage.vue') },
    { path: '/:pathMatch(.*)*', name: 'not-found', component: () => import('./pages/NotFoundPage.vue') },
  ],
});
