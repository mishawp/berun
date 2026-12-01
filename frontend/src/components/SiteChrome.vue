<script setup>
import { useRoute } from 'vue-router';
import { session } from '../lib/session';
import SvgIcon from './SvgIcon.vue';
import BaseLink from './BaseLink.vue';

const route = useRoute();
defineProps({ section: String });
const desktop = [
  ['/', 'Главная'], ['/catalog', 'Каталог'], ['/how', 'Как это работает'],
];
const mobile = [
  ['/catalog', 'search', 'Поиск', ['home', 'catalog']],
  ['/favorites', 'heart', 'Избранное', ['favorites']],
  ['/new', 'plus', 'Заявка', ['new', 'edit']],
  ['/messages', 'message', 'Сообщения', ['messages']],
  ['/profile', 'user', '', ['profile']],
];
</script>

<template>
  <header v-if="section === 'header'" class="site-header">
    <div class="wrap topbar">
      <RouterLink to="/" class="logo" aria-label="Berun, главная">
        <img src="/assets/favicon.svg" alt="" width="36" height="36"><span>berun<span>.</span></span>
      </RouterLink>
      <nav class="topnav" aria-label="Основная навигация">
        <RouterLink v-for="[path, label] in desktop" :key="path" :to="path">{{ label }}</RouterLink>
      </nav>
      <div class="header-actions">
        <RouterLink class="icon-button header-icon" to="/favorites" aria-label="Избранное" title="Избранное">
          <SvgIcon name="heart" />
        </RouterLink>
        <RouterLink class="icon-button header-icon" to="/messages" aria-label="Сообщения" title="Сообщения">
          <SvgIcon name="message" /><span v-if="session.unread" class="badge">{{ session.unread > 99 ? '99+' : session.unread }}</span>
        </RouterLink>
        <RouterLink class="login-link" to="/profile"><SvgIcon name="user" :size="19" /><span>{{ session.user ? 'Профиль' : 'Войти' }}</span></RouterLink>
        <BaseLink to="/new" icon="plus" kind="button header-create">
          <span class="desktop-label">Разместить заявку</span><span class="compact-label">Заявка</span>
        </BaseLink>
      </div>
    </div>
  </header>
  <template v-else>
    <footer class="site-footer">
      <div class="wrap footer-inner">
        <RouterLink to="/" class="logo" aria-label="Berun, главная">
          <img src="/assets/favicon.svg" alt="" width="30" height="30"><span>berun<span>.</span></span>
        </RouterLink>
        <div class="footer-links">
          <RouterLink to="/how">Как это работает</RouterLink>
          <RouterLink to="/support">Поддержка</RouterLink>
          <RouterLink v-if="session.user?.role === 'admin'" to="/admin">Модерация</RouterLink>
        </div>
        <span class="footer-copy">© Berun</span>
      </div>
    </footer>
    <nav class="mobile-nav" aria-label="Навигация на телефоне">
      <RouterLink v-for="[path, icon, label, pages] in mobile" :key="path" :to="path"
                  :aria-current="pages.includes(route.name) ? 'page' : undefined">
        <SvgIcon :name="icon" />
        <span v-if="icon === 'message' && session.unread" class="badge">{{ session.unread > 99 ? '99+' : session.unread }}</span>
        <span>{{ label || (session.user ? 'Профиль' : 'Войти') }}</span>
      </RouterLink>
    </nav>
  </template>
</template>
