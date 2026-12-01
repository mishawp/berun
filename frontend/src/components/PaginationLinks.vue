<script setup>
import BaseLink from './BaseLink.vue';
defineProps({ page: Number, pages: Number, to: Function });
</script>

<template>
  <nav v-if="pages > 1" class="pagination" aria-label="Страницы">
    <BaseLink v-if="page > 1" :to="to(page - 1)" kind="secondary">Предыдущая</BaseLink>
    <span>Страница {{ page }} из {{ pages }}</span>
    <BaseLink v-if="page < pages" :to="to(page + 1)" kind="secondary">Следующая</BaseLink>
  </nav>
</template>
