<script setup>
import { computed, defineAsyncComponent, reactive, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { api, queryString } from '../lib/api';
import { useData } from '../lib/composables';
import { money, plural } from '../lib/format';
import { categoryName } from '../lib/session';
import BaseLink from '../components/BaseLink.vue';
import CatalogFields from '../components/CatalogFields.vue';
import EmptyState from '../components/EmptyState.vue';
import ListingGrid from '../components/ListingGrid.vue';
import PaginationLinks from '../components/PaginationLinks.vue';
import RequestState from '../components/RequestState.vue';
import SvgIcon from '../components/SvgIcon.vue';

const RequestMap = defineAsyncComponent(() => import('../components/RequestMap.vue'));
const route = useRoute();
const router = useRouter();
const page = computed(() => Math.max(1, Number.parseInt(route.query.page) || 1));
const mapView = computed(() => route.query.view === 'map');
const form = reactive({ q: '', category: '', city: '', budget: '' });
const sort = computed({
  get: () => route.query.sort || 'latest',
  set: value => router.push({ query: { ...route.query, sort: value === 'latest' ? undefined : value, page: undefined } }),
});
watch(() => route.query, query => {
  for (const key of Object.keys(form)) form[key] = typeof query[key] === 'string' ? query[key] : '';
}, { immediate: true });

const filters = computed(() => queryString({
  q: route.query.q, category: route.query.category, city: route.query.city,
  budget: route.query.budget, sort: route.query.sort, limit: 24, offset: (page.value - 1) * 24,
}));
const { data, loading, error, reload } = useData(filters, signal => api('/listings?' + filters.value, { signal }));
function search() {
  router.push({ query: {
    q: form.q.trim() || undefined, category: form.category || undefined, city: form.city || undefined,
    budget: form.budget || undefined, view: route.query.view, sort: route.query.sort,
  } });
}
</script>

<template>
  <section class="page-head">
    <h1>{{ route.query.category ? categoryName(route.query.category) : 'Каталог заявок' }}</h1>
    <p>Найдите людей, которым нужна ваша вещь.</p>
  </section>
  <form class="filterbar" role="search" @submit.prevent="search">
    <label class="filter-search">
      <span class="sr-only">Что вы хотите продать?</span><SvgIcon name="search" :size="19" />
      <input v-model="form.q" name="q" maxlength="120" placeholder="Что вы хотите продать?">
    </label>
    <label><span class="sr-only">Категория</span><CatalogFields v-model="form.category" kind="category" placeholder="Все категории" /></label>
    <label><span class="sr-only">Город</span><CatalogFields v-model="form.city" kind="city" placeholder="Все города" /></label>
    <label><span class="sr-only">Бюджет до</span><input v-model="form.budget" type="number" min="1" max="100000000" placeholder="Бюджет до, ₽"></label>
    <button class="button">Найти</button>
  </form>
  <div class="catalog-tools">
    <span v-if="data">{{ data.total }} {{ plural(data.total, {one:'заявка', few:'заявки', many:'заявок'}) }}</span><span v-else></span>
    <div>
      <label class="sort">
        <span class="sr-only">Сортировка</span>
        <select v-model="sort"><option value="latest">Сначала новые</option><option value="budget-high">Сначала дороже</option><option value="budget-low">Сначала дешевле</option></select>
      </label>
      <BaseLink :to="{query:{...route.query, view:mapView ? undefined : 'map'}}" :icon="mapView ? 'list' : 'map'" kind="secondary">
        {{ mapView ? 'Списком' : 'На карте' }}
      </BaseLink>
    </div>
  </div>
  <RequestState :error="error" :loading="loading && !data" @retry="reload()">
    <template v-if="data?.items.length">
      <div v-if="mapView" class="map-layout">
        <RequestMap :items="data.items" />
        <div class="map-results">
          <RouterLink v-for="item in data.items" :key="item.id" :to="'/request/' + item.id">
            <strong>{{ item.title }}</strong><span>{{ item.city }} · до {{ money(item.budget) }}</span>
          </RouterLink>
        </div>
      </div>
      <ListingGrid v-else :items="data.items" />
    </template>
    <EmptyState v-else icon="search" title="Заявки не найдены" text="Попробуйте другой запрос или сбросьте фильтры.">
      <BaseLink to="/catalog" kind="secondary">Сбросить фильтры</BaseLink>
    </EmptyState>
    <PaginationLinks v-if="data" :page="page" :pages="Math.ceil(data.total / 24)" :to="number => ({query:{...route.query, page:number}})" />
  </RequestState>
</template>
