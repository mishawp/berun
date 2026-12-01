<script setup>
import { ref, watch } from 'vue';
import { useRouter } from 'vue-router';
import { api } from '../lib/api';
import { useData, useSubmit } from '../lib/composables';
import { bootstrap, notify, session } from '../lib/session';
import AuthGate from '../components/AuthGate.vue';
import AvatarIcon from '../components/AvatarIcon.vue';
import BaseLink from '../components/BaseLink.vue';
import EmptyState from '../components/EmptyState.vue';
import ListingGrid from '../components/ListingGrid.vue';
import RequestState from '../components/RequestState.vue';
import SvgIcon from '../components/SvgIcon.vue';

const router = useRouter();
const name = ref('');
watch(() => session.user?.name, current => { name.value = current || ''; }, { immediate:true });
const { data, loading, error, reload } = useData(() => session.user?.id, signal =>
  session.user ? api('/listings?scope=mine&limit=100', { signal }) : Promise.resolve(null));
const { submit, pending, error: submitError } = useSubmit();

function save() {
  submit(async () => {
    session.user = await api('/profile', { method:'PATCH', data:{name:name.value.trim()} });
    notify('Имя сохранено');
  });
}
async function logout() {
  try {
    await api('/logout', { method:'POST' });
    session.user = null;
    session.favorites.clear();
    session.unread = 0;
    await bootstrap();
    notify('Вы вышли из аккаунта');
    await router.push('/');
  } catch (cause) {
    notify(cause.message);
  }
}
</script>

<template>
  <AuthGate title="Личный кабинет">
    <div class="profile-head">
      <div><AvatarIcon :name="session.user.name" :id="session.user.id" /><h1>{{ session.user.name }}</h1><p>{{ session.user.email }}</p></div>
      <button class="secondary" @click="logout"><SvgIcon name="logOut" :size="18" />Выйти</button>
    </div>
    <nav class="profile-nav" aria-label="Личный кабинет">
      <BaseLink to="/favorites" icon="heart" kind="secondary">Избранное</BaseLink>
      <BaseLink to="/messages" icon="message" kind="secondary">Сообщения</BaseLink>
      <BaseLink to="/support" icon="help" kind="secondary">Поддержка</BaseLink>
      <BaseLink v-if="session.user.role === 'admin'" to="/admin" icon="shield" kind="secondary">Модерация</BaseLink>
    </nav>
    <details class="surface profile-settings">
      <summary>Настройки профиля</summary>
      <form class="stack" @submit.prevent="save">
        <div class="field"><label for="profile-name">Имя</label><input id="profile-name" v-model="name" minlength="2" maxlength="100" required></div>
        <p v-if="submitError" class="form-error" role="alert">{{ submitError }}</p>
        <div><button class="button" type="submit" :disabled="pending">Сохранить имя</button></div>
      </form>
    </details>
    <div class="section-head"><h2>Мои заявки</h2><BaseLink to="/new" icon="plus">Новая заявка</BaseLink></div>
    <RequestState :error="error" :loading="loading && !data" @retry="reload()">
      <ListingGrid v-if="data?.items.length" :items="data.items" show-status />
      <EmptyState v-else icon="clipboard" title="У вас пока нет заявок" text="Опишите, что вы хотите купить." />
    </RequestState>
  </AuthGate>
</template>
