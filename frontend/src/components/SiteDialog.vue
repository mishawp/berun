<script setup>
import { computed, nextTick, ref, watch } from 'vue';
import { useRouter } from 'vue-router';
import { api } from '../lib/api';
import { useSubmit } from '../lib/composables';
import { bootstrap, modal, notify } from '../lib/session';
import SvgIcon from './SvgIcon.vue';

const router = useRouter();
const native = ref(null);
const register = ref(false);
const { submit, pending, error } = useSubmit();

const titles = {
  offer: 'Предложить товар',
  report: 'Пожаловаться на заявку',
  ticket: 'Обращение в поддержку',
  phone: 'Телефон покупателя',
  share: 'Ссылка на заявку',
};
const title = computed(() => modal.value?.type === 'auth'
  ? (register.value ? 'Создать аккаунт' : 'Войти в Berun')
  : titles[modal.value?.type]);

watch(modal, async (current, previous) => {
  if (current?.type !== previous?.type) register.value = false;
  error.value = '';
  await nextTick();
  if (current && !native.value.open) native.value.showModal();
  if (!current && native.value.open) native.value.close();
  if (current?.type === 'share') native.value.querySelector('input')?.select();
});

function close() {
  modal.value = null;
}

function switchMode() {
  register.value = !register.value;
  error.value = '';
}

function save(event) {
  const values = new FormData(event.currentTarget);
  const current = modal.value;
  const field = name => values.get(name)?.trim() ?? '';
  submit(async () => {
    switch (current.type) {
      case 'auth': {
        const creating = register.value;
        const data = { email: field('email'), password: values.get('password') };
        if (creating) data.name = field('name');
        await api(creating ? '/register' : '/login', { method: 'POST', data });
        await bootstrap();
        close();
        notify(creating ? 'Аккаунт создан' : 'Вы вошли в аккаунт');
        await current.action?.();
        break;
      }
      case 'offer': {
        const data = { body: field('body'), price: Number(field('price')) };
        const chat = await api('/listings/' + current.item.id + '/offers', { method: 'POST', data });
        close();
        notify('Предложение отправлено');
        await router.push('/messages/' + chat.id);
        break;
      }
      case 'report':
      case 'ticket': {
        const listingId = current.id || null;
        const data = { subject: listingId ? 'Жалоба на заявку №' + listingId : field('subject'), body: field('body'), listing_id: listingId };
        const ticket = await api('/tickets', { method: 'POST', data });
        close();
        notify(listingId ? 'Жалоба отправлена' : 'Обращение создано');
        await router.push('/support/' + ticket.id);
        break;
      }
    }
  });
}
</script>

<template>
  <dialog ref="native" aria-labelledby="dialog-title" @cancel.prevent="close">
    <template v-if="modal">
      <div class="dialog-head">
        <h2 id="dialog-title">{{ title }}</h2>
        <button class="icon-button" type="button" aria-label="Закрыть" @click="close"><SvgIcon name="close" /></button>
      </div>
      <a v-if="modal.type === 'phone'" class="button" :href="'tel:' + modal.phone.replace(/[^+\d]/g, '')">
        <SvgIcon name="phone" :size="19" />{{ modal.phone }}
      </a>
      <div v-else-if="modal.type === 'share'" class="field">
        <label for="share-link">Ссылка</label><input id="share-link" :value="modal.link" readonly>
      </div>
      <template v-else>
        <p v-if="modal.type === 'offer'" class="muted">{{ modal.item.title }}</p>
        <p v-if="modal.type === 'offer' && modal.item.demo" class="notice">На демонстрационную заявку можно отправить предложение для проверки чата.</p>
        <form class="stack" @submit.prevent="save">
          <template v-if="modal.type === 'auth'">
            <div v-if="register" class="field">
              <label for="auth-name">Имя</label><input id="auth-name" name="name" autocomplete="name" required minlength="2" maxlength="100">
            </div>
            <div class="field">
              <label for="auth-email">Электронная почта</label><input id="auth-email" name="email" type="email" autocomplete="email" required maxlength="254">
            </div>
            <div class="field">
              <label for="auth-password">Пароль</label>
              <input id="auth-password" name="password" type="password" :autocomplete="register ? 'new-password' : 'current-password'" required minlength="8" maxlength="128">
              <small v-if="register">От 8 символов</small>
            </div>
          </template>
          <template v-else>
            <div v-if="modal.type === 'offer'" class="field">
              <label for="offer-price">Ваша цена, ₽</label><input id="offer-price" name="price" type="number" min="1" max="100000000" required>
            </div>
            <div v-if="modal.type === 'ticket'" class="field">
              <label for="ticket-subject">Тема</label><input id="ticket-subject" name="subject" minlength="2" maxlength="100" required>
            </div>
            <div class="field">
              <label for="dialog-body">{{ modal.type === 'offer' ? 'Сообщение покупателю' : modal.type === 'report' ? 'Причина жалобы' : 'Сообщение' }}</label>
              <textarea id="dialog-body" name="body" rows="4" maxlength="3000" required :placeholder="modal.type === 'offer' ? 'Опишите вещь и её состояние' : undefined"></textarea>
            </div>
          </template>
          <p v-if="error" class="form-error" role="alert">{{ error }}</p>
          <button class="button" type="submit" :disabled="pending">
            {{ modal.type === 'auth' ? (register ? 'Зарегистрироваться' : 'Войти') : {offer:'Отправить предложение', report:'Отправить жалобу', ticket:'Создать обращение'}[modal.type] }}
          </button>
          <button v-if="modal.type === 'auth'" type="button" class="plain" :disabled="pending" @click="switchMode">
            {{ register ? 'Уже есть аккаунт? Войти' : 'Создать аккаунт' }}
          </button>
        </form>
      </template>
    </template>
  </dialog>
</template>
