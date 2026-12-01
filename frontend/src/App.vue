<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { api } from './lib/api';
import { bootstrap, modal, session, toast } from './lib/session';
import RequestState from './components/RequestState.vue';
import SiteChrome from './components/SiteChrome.vue';
import SiteDialog from './components/SiteDialog.vue';

const route = useRoute();
const main = ref(null);
const ready = ref(false);
const error = ref('');
let timer;

async function load() {
  error.value = '';
  try {
    await bootstrap();
    ready.value = true;
  } catch (cause) {
    error.value = cause.message;
  }
}

watch(() => route.path, async (path, previous) => {
  if (!previous || path === previous || modal.value) return;
  await nextTick();
  main.value?.focus({ preventScroll: true });
});

onMounted(() => {
  load();
  timer = setInterval(async () => {
    const user = session.user;
    if (!user || document.hidden) return;
    try {
      const { count } = await api('/unread');
      if (session.user === user) session.unread = count;
    } catch {
      // The next poll retries after a temporary network failure.
    }
  }, 6000);
});
onBeforeUnmount(() => clearInterval(timer));
</script>

<template>
  <a class="skip" href="#main" @click.prevent="main?.focus()">К содержанию</a>
  <SiteChrome section="header" />
  <main id="main" ref="main" class="wrap" :class="{ 'home-main': route.name === 'home' }" tabindex="-1">
    <RequestState :loading="!ready" :error="error" @retry="load"><RouterView /></RequestState>
  </main>
  <SiteChrome section="footer" />
  <SiteDialog />
  <div class="toast" :class="{ show: toast }" role="status" aria-live="polite">{{ toast }}</div>
</template>
