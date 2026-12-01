<script setup>
import EmptyState from './EmptyState.vue';
import { requireAuth, session } from '../lib/session';
defineProps({ title: String });
</script>

<template>
  <slot v-if="session.user" />
  <template v-else>
    <div class="page-head"><h1>{{ title }}</h1></div>
    <EmptyState icon="user" title="Войдите в аккаунт" text="Создавайте заявки, общайтесь в чате и сохраняйте избранное.">
      <button class="button" @click="requireAuth()">Войти или зарегистрироваться</button>
    </EmptyState>
  </template>
</template>
