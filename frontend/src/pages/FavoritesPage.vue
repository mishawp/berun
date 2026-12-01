<script setup>
import { api } from '../lib/api';
import { useData } from '../lib/composables';
import { session } from '../lib/session';
import AuthGate from '../components/AuthGate.vue';
import BaseLink from '../components/BaseLink.vue';
import EmptyState from '../components/EmptyState.vue';
import ListingGrid from '../components/ListingGrid.vue';
import RequestState from '../components/RequestState.vue';

const { data, loading, error, reload } = useData(() => session.user?.id, signal =>
  session.user ? api('/listings?scope=saved&limit=100', { signal }) : Promise.resolve(null));
</script>

<template>
  <AuthGate title="Избранное">
    <div class="page-head"><h1>Избранное</h1><p>Заявки, которые вы сохранили.</p></div>
    <RequestState :error="error" :loading="loading && !data" @retry="reload()">
      <ListingGrid v-if="data?.items.length" :items="data.items" @favorite-changed="reload()" />
      <EmptyState v-else icon="heart" title="Здесь пока пусто" text="Нажмите на сердечко на карточке, чтобы сохранить заявку.">
        <BaseLink to="/catalog" kind="secondary">Открыть каталог</BaseLink>
      </EmptyState>
    </RequestState>
  </AuthGate>
</template>
