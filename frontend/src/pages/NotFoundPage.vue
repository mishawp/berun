<script setup>
import BaseLink from '../components/BaseLink.vue';
import EmptyState from '../components/EmptyState.vue';
</script>

<template>
  <EmptyState title="Страница не найдена" text="Откройте главную или проверьте адрес."><BaseLink to="/">На главную</BaseLink></EmptyState>
</template>
