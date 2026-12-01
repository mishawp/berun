<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { api } from '../lib/api';
import { useData } from '../lib/composables';
import { session } from '../lib/session';
import AuthGate from '../components/AuthGate.vue';
import AvatarIcon from '../components/AvatarIcon.vue';
import BaseLink from '../components/BaseLink.vue';
import ChatBubble from '../components/ChatBubble.vue';
import ChatComposer from '../components/ChatComposer.vue';
import EmptyState from '../components/EmptyState.vue';
import RequestState from '../components/RequestState.vue';

const route = useRoute();
const id = computed(() => Number(route.params.id) || null);
const log = ref(null);
const list = useData(() => session.user?.id, signal =>
  session.user ? api('/chats', { signal }) : Promise.resolve([]));
const selected = useData(() => [id.value, session.user?.id], signal =>
  session.user && id.value ? api('/chats/' + id.value, { signal }) : Promise.resolve(null));
const thread = computed(() => selected.data.value?.thread);
const peer = item => item.owner_id === session.user?.id ? item.seller : item.buyer;
let timer;

watch(selected.data, async data => {
  if (!data) return;
  const previous = log.value;
  const atBottom = !previous || previous.scrollHeight - previous.scrollTop - previous.clientHeight < 75;
  await nextTick();
  if (log.value && atBottom) log.value.scrollTop = log.value.scrollHeight;
  if (!data.messages.some(row => row.sender_id !== session.user?.id && !row.read_at)) return;
  const user = session.user;
  try {
    const result = await api('/chats/' + data.thread.id + '/read', { method:'POST' });
    if (session.user === user) {
      session.unread = result.unread;
      list.reload({ quiet:true });
    }
  } catch {
    // Retry while the conversation is open.
  }
});

onMounted(() => {
  timer = setInterval(() => {
    if (!session.user || document.hidden) return;
    if (!list.loading.value) list.reload({ quiet:true });
    if (id.value && !selected.loading.value) selected.reload({ quiet:true });
  }, 4000);
});
onBeforeUnmount(() => clearInterval(timer));

async function send(body) {
  await api('/chats/' + id.value + '/messages', { method:'POST', data:{body} });
  await Promise.all([list.reload({ quiet:true }), selected.reload({ quiet:true })]);
  await nextTick();
  if (log.value) log.value.scrollTop = log.value.scrollHeight;
}
</script>

<template>
  <AuthGate title="Сообщения">
    <div class="page-head"><h1>Сообщения</h1><p>Предложения и переписка по заявкам.</p></div>
    <RequestState :error="list.error.value" :loading="list.loading.value && !list.data.value" @retry="list.reload()">
      <EmptyState v-if="!list.data.value?.length && !id" icon="message" title="Диалогов пока нет" text="Откройте заявку и отправьте предложение, чтобы начать переписку.">
        <BaseLink to="/catalog" kind="secondary">Открыть каталог</BaseLink>
      </EmptyState>
      <div v-else class="chat-layout" :class="{'has-thread': id}">
        <nav class="thread-list" aria-label="Диалоги">
          <RouterLink v-for="item in list.data.value || []" :key="item.id" :to="'/messages/' + item.id"
                      class="thread-link" :class="{selected: item.id === id}">
            <AvatarIcon :name="peer(item)" :id="item.seller_id" />
            <span><strong>{{ peer(item) }}</strong><small>{{ item.title }}</small><span class="thread-preview">{{ item.last_body }}</span></span>
            <span v-if="item.unread" class="count-pill">{{ item.unread }}</span>
          </RouterLink>
        </nav>
        <section class="chat-main">
          <RequestState :error="selected.error.value" :loading="selected.loading.value && !thread" @retry="selected.reload()">
            <template v-if="thread">
              <div class="chat-heading">
                <BaseLink to="/messages" icon="back" kind="text-link back-link">Диалоги</BaseLink>
                <div><h2>{{ peer(thread) }}</h2><RouterLink :to="'/request/' + thread.listing_id">{{ thread.title }}</RouterLink></div>
              </div>
              <div id="chat-log" ref="log" class="chat-log" aria-live="polite">
                <ChatBubble v-for="message in selected.data.value.messages" :key="message.id" :message="message" :mine="message.sender_id === session.user.id" />
              </div>
              <ChatComposer v-if="thread.status !== 'hidden'" :key="id" label="Сообщение" :send="send" />
              <p v-else class="muted chat-closed">Переписка закрыта модератором.</p>
            </template>
            <EmptyState v-else icon="message" title="Выберите диалог" text="Откройте переписку из списка." />
          </RequestState>
        </section>
      </div>
    </RequestState>
  </AuthGate>
</template>
