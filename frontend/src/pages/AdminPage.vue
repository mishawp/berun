<script setup>
import { computed } from 'vue';
import { useRoute } from 'vue-router';
import { api } from '../lib/api';
import { useData, useSubmit } from '../lib/composables';
import { statusLabel } from '../lib/format';
import { notify, session } from '../lib/session';
import AuthGate from '../components/AuthGate.vue';
import EmptyState from '../components/EmptyState.vue';
import PaginationLinks from '../components/PaginationLinks.vue';
import RequestState from '../components/RequestState.vue';
import TicketRows from '../components/TicketRows.vue';

const route = useRoute();
const isAdmin = computed(() => session.user?.role === 'admin');
const page = computed(() => Math.max(1, Number.parseInt(route.query.page) || 1));
const { data, loading, error, reload } = useData(() => [page.value, isAdmin.value], async signal => {
  if (!isAdmin.value) return null;
  const [listings, tickets] = await Promise.all([
    api('/listings?scope=admin&limit=24&offset=' + (page.value - 1) * 24, { signal }),
    api('/tickets?all_users=true', { signal }),
  ]);
  return { listings, tickets };
});
const { pending, error: statusError, submit } = useSubmit();

function moderate(item) {
  submit(async () => {
    const status = item.status === 'hidden' ? 'active' : 'hidden';
    await api('/admin/listings/' + item.id, { method:'PATCH', data:{status} });
    await reload();
    notify('Статус обновлён');
  });
}
</script>

<template>
  <AuthGate title="Модерация">
    <div class="page-head"><h1>Модерация</h1><p>Заявки пользователей, жалобы и обращения.</p></div>
    <EmptyState v-if="!isAdmin" title="Доступ ограничен" text="Этот раздел доступен администраторам." />
    <RequestState v-else :error="error" :loading="loading && !data" @retry="reload()">
      <template v-if="data">
        <section class="surface ticket-section"><h2>Обращения</h2><TicketRows :items="data.tickets" admin /></section>
        <section class="surface ticket-section">
          <h2>Заявки</h2>
          <p v-if="statusError" class="form-error" role="alert">{{ statusError }}</p>
          <div class="rows">
            <div v-for="item in data.listings.items" :key="item.id" class="row">
              <div><RouterLink :to="'/request/' + item.id"><strong>{{ item.title }}</strong></RouterLink><p>{{ item.author }} · {{ item.city }}</p></div>
              <span class="status" :class="item.status">{{ statusLabel(item.status) }}</span>
              <button class="secondary small" :disabled="pending" @click="moderate(item)">{{ item.status === 'hidden' ? 'Восстановить' : 'Скрыть' }}</button>
            </div>
          </div>
          <PaginationLinks :page="page" :pages="Math.ceil(data.listings.total / 24)" :to="number => ({ query: { page:number } })" />
        </section>
      </template>
    </RequestState>
  </AuthGate>
</template>
