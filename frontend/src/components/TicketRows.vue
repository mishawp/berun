<script setup>
import SvgIcon from './SvgIcon.vue';
defineProps({ items: {type: Array, default: () => []}, admin: Boolean });
</script>

<template>
  <div v-if="items.length" class="rows">
    <RouterLink v-for="item in items" :key="item.id" class="row" :to="(admin ? '/admin/ticket/' : '/support/') + item.id">
      <div><strong>{{ item.subject }}</strong><p>{{ admin ? item.name + ' · ' : '' }}{{ item.last_body }}</p></div>
      <span class="status" :class="item.status === 'open' ? 'active' : 'closed'">{{ item.status === 'open' ? 'Открыто' : 'Закрыто' }}</span>
      <SvgIcon name="chevron" :size="17" />
    </RouterLink>
  </div>
  <p v-else class="muted">Обращений пока нет.</p>
</template>
