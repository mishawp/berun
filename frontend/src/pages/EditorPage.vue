<script setup>
import { computed, defineAsyncComponent, reactive, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { api } from '../lib/api';
import { useData, useSubmit } from '../lib/composables';
import { notify, session } from '../lib/session';
import AuthGate from '../components/AuthGate.vue';
import BaseLink from '../components/BaseLink.vue';
import CatalogFields from '../components/CatalogFields.vue';
import EmptyState from '../components/EmptyState.vue';
import RequestState from '../components/RequestState.vue';

const RequestMap = defineAsyncComponent(() => import('../components/RequestMap.vue'));
const route = useRoute();
const router = useRouter();
const id = computed(() => route.params.id);
const title = computed(() => id.value ? 'Редактировать заявку' : 'Новая заявка');
const form = reactive({ title:'', category:'', city:'', description:'', budget:'', phone:'', remove_photo:false });
const coordinates = ref(null);
const mapCenter = ref(null);
const mapOpen = ref(false);
const { pending, error: submitError, submit } = useSubmit();
const { data: listing, loading, error, reload } = useData(() => [id.value, session.user?.id], signal =>
  id.value && session.user ? api('/listings/' + id.value, { signal }) : Promise.resolve({}));
const canEdit = computed(() => !id.value || listing.value?.owner_id === session.user?.id);

watch(listing, item => {
  if (!item) return;
  for (const key of Object.keys(form)) form[key] = item[key] ?? (key === 'remove_photo' ? false : '');
  coordinates.value = item.lat == null ? null : { lat:item.lat, lon:item.lon };
  updateMap();
});
function updateMap() {
  mapCenter.value = coordinates.value ? [coordinates.value.lat, coordinates.value.lon] : session.cities[form.city] || null;
}
function cityChanged() {
  coordinates.value = null;
  updateMap();
}
function encodePhoto(file) {
  if (file.size > 3_400_000) return Promise.reject(new Error('Выберите фотографию размером до 3,4 МБ.'));
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result.split(',')[1]);
    reader.onerror = () => reject(new Error('Не удалось прочитать фотографию.'));
    reader.readAsDataURL(file);
  });
}
function save(event) {
  const file = new FormData(event.currentTarget).get('photo');
  submit(async () => {
    const data = {
      ...form, title: form.title.trim(), description: form.description.trim(),
      budget: Number(form.budget), phone: form.phone.trim() || null, ...coordinates.value,
      photo: file?.size ? await encodePhoto(file) : null,
    };
    const result = await api(id.value ? '/listings/' + id.value : '/listings', { method:id.value ? 'PUT' : 'POST', data });
    notify(id.value ? 'Изменения сохранены' : 'Заявка опубликована');
    await router.push('/request/' + result.id);
  });
}
</script>

<template>
  <AuthGate :title="title">
    <BaseLink :to="id ? '/request/' + id : '/'" icon="back" kind="text-link back-link">{{ id ? 'К заявке' : 'На главную' }}</BaseLink>
    <section class="page-head"><h1>{{ title }}</h1><p>Опишите вещь и укажите, сколько готовы заплатить.</p></section>
    <RequestState :error="error" :loading="loading && !listing" @retry="reload()">
      <EmptyState v-if="!canEdit" title="Заявка недоступна" text="Эту заявку может редактировать только автор." />
      <form v-else :key="id || 'new'" class="surface form-surface stack" @submit.prevent="save">
        <div class="field">
          <label for="listing-title">Что вы хотите купить?</label>
          <input id="listing-title" v-model="form.title" placeholder="Например, плёночный фотоаппарат Olympus" required minlength="4" maxlength="120">
        </div>
        <div class="form-row">
          <div class="field">
            <label for="listing-category">Категория</label>
            <CatalogFields id="listing-category" v-model="form.category" kind="category" placeholder="Выберите категорию" required />
          </div>
          <div class="field">
            <label for="listing-budget">Бюджет до, ₽</label>
            <input id="listing-budget" v-model="form.budget" type="number" min="1" max="100000000" required>
          </div>
        </div>
        <div class="field">
          <label for="listing-description">Описание</label>
          <textarea id="listing-description" v-model="form.description" rows="4" minlength="10" maxlength="3000" required
                    placeholder="Модель, размер, состояние и другие важные детали"></textarea>
        </div>
        <div class="field">
          <label for="listing-city">Город</label>
          <CatalogFields id="listing-city" v-model="form.city" kind="city" placeholder="Выберите город" required @change="cityChanged" />
        </div>
        <details @toggle="mapOpen = $event.target.open">
          <summary>Указать место встречи на карте</summary>
          <p class="muted">Отметьте общественное место. С клавиатуры можно переместить карту стрелками и нажать Enter.</p>
          <template v-if="mapOpen">
            <RequestMap v-if="mapCenter" id="editor-map" class="editor-map" :center="mapCenter" label="Выбор места встречи" editable @choose="coordinates = $event" />
            <p v-else class="muted">Сначала выберите город.</p>
            <p v-if="coordinates" class="muted">Метка установлена</p>
          </template>
        </details>
        <div class="field">
          <label for="listing-photo">Фото для примера</label>
          <input id="listing-photo" name="photo" type="file" accept="image/jpeg,image/png,image/webp" aria-describedby="photo-hint">
          <small id="photo-hint">JPEG, PNG или WebP до 3,4 МБ</small>
        </div>
        <label v-if="listing?.image" class="check-field"><input v-model="form.remove_photo" type="checkbox"> Удалить текущее фото</label>
        <div class="field">
          <label for="listing-phone">Телефон для звонков</label>
          <input id="listing-phone" v-model="form.phone" type="tel" maxlength="25" placeholder="+7" aria-describedby="phone-hint">
          <small id="phone-hint">По желанию. Номер увидят только пользователи, которые вошли в аккаунт.</small>
        </div>
        <p v-if="submitError" class="form-error" role="alert">{{ submitError }}</p>
        <div><button class="button" type="submit" :disabled="pending">{{ id ? 'Сохранить изменения' : 'Опубликовать заявку' }}</button></div>
      </form>
    </RequestState>
  </AuthGate>
</template>
