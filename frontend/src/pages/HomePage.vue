<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { api } from '../lib/api';
import { useData } from '../lib/composables';
import { plural } from '../lib/format';
import { session } from '../lib/session';
import BaseLink from '../components/BaseLink.vue';
import EmptyState from '../components/EmptyState.vue';
import GuideSteps from '../components/GuideSteps.vue';
import ListingGrid from '../components/ListingGrid.vue';
import RequestState from '../components/RequestState.vue';
import SvgIcon from '../components/SvgIcon.vue';

const router = useRouter();
const query = ref('');
const popular = ['iPhone', 'Ноутбук', 'Велосипед', 'Камера', 'Игровая приставка', 'Книга'];
const { data, error, loading, reload } = useData(() => 'home', signal => api('/listings?limit=8', { signal }));
function search() {
  router.push({ name: 'catalog', query: query.value.trim() ? { q: query.value.trim() } : {} });
}
</script>

<template>
  <section class="hero" data-enter>
    <div class="hero-copy">
      <h1>Здесь ищут то,<br>что вы можете продать</h1>
      <p>Найдите покупателя для своей вещи. Или расскажите, что хотите купить, и получите предложения от продавцов.</p>
      <form class="hero-search" role="search" @submit.prevent="search">
        <label class="sr-only" for="hero-q">Поиск по заявкам</label><SvgIcon name="search" :size="22" />
        <input id="hero-q" v-model="query" name="q" maxlength="120" placeholder="Что вы хотите продать?">
        <button class="button">Найти</button>
      </form>
      <div class="popular">
        <span>Часто ищут</span>
        <RouterLink v-for="word in popular" :key="word" :to="{name:'catalog', query:{q:word}}">{{ word }}</RouterLink>
      </div>
    </div>
    <div class="hero-art"><img src="/assets/hero.webp" alt="" width="810" height="540" fetchpriority="high"></div>
  </section>
  <nav class="categories" aria-label="Категории">
    <RouterLink v-for="[id, name, icon] in [['', 'Все категории', 'grid'], ...session.categories]" :key="id"
                class="category" :class="{selected: !id}" :to="{name:'catalog', query:id ? {category:id} : {}}">
      <SvgIcon :name="icon" :size="25" /><span>{{ name }}</span>
    </RouterLink>
  </nav>
  <div class="home-columns">
    <section aria-labelledby="latest">
      <div class="section-head">
        <div><h2 id="latest">Последние заявки</h2><p>Что люди хотят купить прямо сейчас</p></div>
        <div class="section-actions">
          <BaseLink to="/catalog?view=map" icon="map" kind="secondary small">На карте</BaseLink>
          <RouterLink to="/catalog" class="text-link see-all">Смотреть все<SvgIcon name="chevron" :size="16" /></RouterLink>
        </div>
      </div>
      <RequestState :error="error" :loading="loading && !data" @retry="reload()">
        <ListingGrid v-if="data?.items.length" :items="data.items" />
        <EmptyState v-else icon="clipboard" title="Заявок пока нет" text="Разместите первую заявку.">
          <BaseLink to="/new">Разместить заявку</BaseLink>
        </EmptyState>
      </RequestState>
    </section>
    <aside class="home-aside">
      <section class="aside-panel how-panel">
        <div class="aside-title"><span class="tile-icon"><SvgIcon name="clipboard" /></span><h2>Как это работает?</h2></div>
        <GuideSteps />
        <RouterLink class="text-link" to="/how">Подробнее<SvgIcon name="chevron" :size="15" /></RouterLink>
      </section>
      <section v-if="data" class="aside-panel count-panel">
        <span class="tile-icon"><SvgIcon name="users" :size="22" /></span>
        <div><strong>{{ data.total.toLocaleString('ru-RU') }} {{ plural(data.total, {one:'активная заявка', few:'активные заявки', many:'активных заявок'}) }}</strong><p>В каталоге Berun</p></div>
      </section>
      <section class="aside-panel create-panel">
        <span class="tile-icon"><SvgIcon name="plus" :size="22" /></span>
        <div><h2>Ищете что-то своё?</h2><p>Укажите, что вам нужно и сколько готовы заплатить.</p></div>
        <BaseLink to="/new" icon="plus">Разместить заявку</BaseLink>
      </section>
    </aside>
  </div>
</template>
