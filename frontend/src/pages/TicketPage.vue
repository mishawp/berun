<script setup>
import { computed, nextTick, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { api } from '../lib/api';
import { useData, useSubmit } from '../lib/composables';
import { notify, session } from '../lib/session';
import AuthGate from '../components/AuthGate.vue';
import BaseLink from '../components/BaseLink.vue';
import ChatBubble from '../components/ChatBubble.vue';
import ChatComposer from '../components/ChatComposer.vue';
import EmptyState from '../components/EmptyState.vue';
import RequestState from '../components/RequestState.vue';

const route = useRoute();
const id = computed(() => route.params.id);
const admin = computed(() => route.name === 'admin-ticket');
const permitted = computed(() => !admin.value || session.user?.role === 'admin');
const { data, loading, error, reload } = useData(() => [id.value, session.user?.id, permitted.value], signal =>
  session.user && permitted.value ? api('/tickets/' + id.value, { signal }) : Promise.resolve(null));
const { pending, error: statusError, submit } = useSubmit();
const log = ref(null);
watch(data, async current => {
  if (!current) return;
  await nextTick();
  if (log.value) log.value.scrollTop = log.value.scrollHeight;
});

async function send(body) {
  await api('/tickets/' + id.value + '/messages', { method:'POST', data:{body} });
  await reload({ quiet:true });
}
function toggleStatus() {
  submit(async () => {
    const status = data.value.ticket.status === 'open' ? 'closed' : 'open';
    await api('/admin/tickets/' + id.value, { method:'PATCH', data:{status} });
    await reload();
    notify('Статус обновлён');
  });
}
</script>

<template>
  <AuthGate title="Обращение в поддержку">
    <BaseLink :to="admin ? '/admin' : '/support'" icon="back" kind="text-link back-link">{{ admin ? 'К модерации' : 'К поддержке' }}</BaseLink>
    <EmptyState v-if="!permitted" title="Доступ ограничен" text="Этот раздел доступен администраторам." />
    <RequestState v-else :error="error" :loading="loading && !data" @retry="reload()">
      <template v-if="data">
        <div class="page-head">
          <h1>{{ data.ticket.subject }}</h1>
          <p>Обращение №{{ data.ticket.id }} · {{ data.ticket.status === 'open' ? 'Открыто' : 'Закрыто' }}</p>
        </div>
        <section class="surface ticket-thread">
          <RouterLink v-if="data.ticket.listing_id" class="text-link" :to="'/request/' + data.ticket.listing_id">Заявка №{{ data.ticket.listing_id }}</RouterLink>
          <div ref="log" class="chat-log">
            <ChatBubble v-for="message in data.messages" :key="message.id" :message="message" :mine="message.author_id === session.user.id"
                        :speaker="message.role === 'admin' ? 'Поддержка Berun' : message.name" />
          </div>
          <ChatComposer v-if="data.ticket.status === 'open'" :key="id" label="Ответ" :send="send" />
          <button v-if="admin" class="secondary" :disabled="pending" @click="toggleStatus">
            {{ data.ticket.status === 'open' ? 'Закрыть обращение' : 'Открыть снова' }}
          </button>
          <p v-if="statusError" class="form-error" role="alert">{{ statusError }}</p>
        </section>
      </template>
    </RequestState>
  </AuthGate>
</template>
