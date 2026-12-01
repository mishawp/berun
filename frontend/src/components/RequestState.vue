<script setup>
import EmptyState from './EmptyState.vue';
defineProps({ loading: Boolean, error: String });
defineEmits(['retry']);
</script>

<template>
  <EmptyState v-if="error" title="Не удалось загрузить данные" :text="error">
    <button class="secondary" @click="$emit('retry')">Повторить</button>
  </EmptyState>
  <div v-else-if="loading" class="loading" role="status"><span class="spinner"></span>Загружаем данные</div>
  <slot v-else />
</template>
