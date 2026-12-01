<script setup>
import { computed, defineAsyncComponent } from 'vue';
import { useRoute } from 'vue-router';
import { api } from '../lib/api';
import { useData, useSubmit } from '../lib/composables';
import { ago, money, statusLabel } from '../lib/format';
import { categoryName, modal, notify, session, withAuth } from '../lib/session';
import AvatarIcon from '../components/AvatarIcon.vue';
import BaseLink from '../components/BaseLink.vue';
import FavoriteButton from '../components/FavoriteButton.vue';
import ListingPhoto from '../components/ListingPhoto.vue';
import RequestState from '../components/RequestState.vue';
import SvgIcon from '../components/SvgIcon.vue';

const RequestMap = defineAsyncComponent(() => import('../components/RequestMap.vue'));
const route = useRoute();
const { data: item, loading, error, reload } = useData(() => [route.params.id, session.user?.id], signal =>
  api('/listings/' + route.params.id, { signal }));
const { submit, pending, error: statusError } = useSubmit();
const mine = computed(() => session.user?.id === item.value?.owner_id);
const mapItems = computed(() => item.value ? [item.value] : []);
const active = computed(() => item.value?.status === 'active');

function offer() {
  const selected = item.value;
  return withAuth(() => { modal.value = { type: 'offer', item: selected }; });
}
function report() {
  const id = item.value.id;
  return withAuth(() => { modal.value = { type: 'report', id }; });
}
function phone() {
  const id = item.value.id;
  return withAuth(async () => {
    const result = await api('/listings/' + id + '/phone');
    modal.value = { type: 'phone', phone: result.phone };
  });
}
function changeStatus() {
  submit(async () => {
    await api('/listings/' + item.value.id + '/status', { method:'PATCH', data:{status: active.value ? 'closed' : 'active'} });
    await reload();
    notify('Статус обновлён');
  });
}
async function share() {
  try {
    await navigator.clipboard.writeText(location.href);
    notify('Ссылка скопирована');
  } catch {
    modal.value = { type:'share', link:location.href };
  }
}
</script>

<template>
  <BaseLink to="/catalog" icon="back" kind="text-link back-link">К каталогу</BaseLink>
  <RequestState :error="error" :loading="loading && !item" @retry="reload()">
    <div v-if="item" class="detail-layout">
      <article>
        <div class="breadcrumbs"><RouterLink :to="{name:'catalog',query:{category:item.category}}">{{ categoryName(item.category) }}</RouterLink><span>{{ item.city }}</span></div>
        <h1>{{ item.title }}</h1>
        <div class="detail-photo"><ListingPhoto :item="item" eager /></div>
        <h2>Что ищет покупатель</h2><p class="detail-description">{{ item.description }}</p>
        <template v-if="item.lat != null">
          <h2>Место встречи</h2><p class="muted location-text"><SvgIcon name="pin" :size="18" />{{ item.city }}</p>
          <RequestMap class="detail-map" :items="mapItems" label="Место встречи на карте" />
        </template>
      </article>
      <aside class="detail-side">
        <div class="detail-panel">
          <span class="status" :class="item.status">{{ statusLabel(item.status) }}</span>
          <div class="detail-price">до {{ money(item.budget) }}</div>
          <RouterLink class="profile-line" :to="'/user/' + item.owner_id">
            <AvatarIcon :name="item.author" :id="item.owner_id" />
            <span><strong>{{ item.author }}</strong><small>{{ item.demo ? 'Демонстрационная заявка' : 'Покупатель' }}</small></span>
            <SvgIcon name="chevron" :size="17" />
          </RouterLink>
          <div v-if="mine" class="stack">
            <BaseLink :to="'/edit/' + item.id" icon="edit">Редактировать заявку</BaseLink>
            <button v-if="item.status !== 'hidden'" class="secondary" :disabled="pending" @click="changeStatus">
              {{ active ? 'Закрыть заявку' : 'Вернуть в каталог' }}
            </button>
            <p v-if="statusError" class="form-error" role="alert">{{ statusError }}</p>
          </div>
          <div v-else-if="active" class="stack">
            <button class="button" @click="offer"><SvgIcon name="message" :size="19" />Предложить товар</button>
            <button v-if="item.has_phone" class="secondary" @click="phone"><SvgIcon name="phone" :size="19" />Показать телефон</button>
          </div>
          <p v-else class="muted">Заявка закрыта.</p>
          <div class="detail-actions">
            <FavoriteButton v-if="!mine && active" :id="item.id" />
            <button class="secondary" @click="share"><SvgIcon name="share" :size="19" />Поделиться</button>
          </div>
          <div class="detail-foot">
            <span>{{ ago(item.created) }}</span>
            <button v-if="!mine" class="plain" @click="report"><SvgIcon name="flag" :size="15" />Пожаловаться</button>
          </div>
        </div>
        <div class="safety-note"><SvgIcon name="shield" :size="19" /><p>Уточняйте детали в чате и проверяйте вещь перед оплатой.</p></div>
      </aside>
    </div>
  </RequestState>
</template>
