<script setup>
import { useRoute } from 'vue-router';
import { api } from '../lib/api';
import { useData } from '../lib/composables';
import AvatarIcon from '../components/AvatarIcon.vue';
import BaseLink from '../components/BaseLink.vue';
import EmptyState from '../components/EmptyState.vue';
import ListingGrid from '../components/ListingGrid.vue';
import RequestState from '../components/RequestState.vue';

const route = useRoute();
const { data, loading, error, reload } = useData(() => route.params.id, async signal => {
  const id = route.params.id;
  const [user, listings] = await Promise.all([api('/users/' + id, { signal }), api('/listings?owner=' + id + '&limit=100', { signal })]);
  return { user, listings };
});
</script>

<template>
  <BaseLink to="/catalog" icon="back" kind="text-link back-link">К каталогу</BaseLink>
  <RequestState :error="error" :loading="loading && !data" @retry="reload()">
    <template v-if="data">
      <div class="profile-head"><div><AvatarIcon :name="data.user.name" :id="data.user.id" /><h1>{{ data.user.name }}</h1></div></div>
      <div class="section-head"><h2>Активные заявки</h2></div>
      <ListingGrid v-if="data.listings.items.length" :items="data.listings.items" />
      <EmptyState v-else icon="clipboard" title="Активных заявок нет" text="Откройте каталог, чтобы посмотреть другие заявки." />
    </template>
  </RequestState>
</template>
