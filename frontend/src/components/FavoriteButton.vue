<script setup>
import { computed, ref } from 'vue';
import { api } from '../lib/api';
import { notify, session, withAuth } from '../lib/session';
import SvgIcon from './SvgIcon.vue';

const props = defineProps({ id: Number, compact: Boolean });
const emit = defineEmits(['changed']);
const saved = computed(() => session.favorites.has(props.id));
const pending = ref(false);

function toggle() {
  if (pending.value) return;
  return withAuth(async () => {
    pending.value = true;
    try {
      const result = await api('/favorites/' + props.id, { method: saved.value ? 'DELETE' : 'PUT' });
      if (result.saved) session.favorites.add(props.id);
      else session.favorites.delete(props.id);
      emit('changed');
      notify(result.saved ? 'Заявка в избранном' : 'Заявка удалена из избранного');
    } finally {
      pending.value = false;
    }
  });
}
</script>

<template>
  <button :class="[compact ? 'card-save icon-button' : 'secondary', { saved }]" :aria-pressed="saved"
          :aria-label="saved ? 'Убрать из избранного' : 'В избранное'" :disabled="pending" @click="toggle">
    <SvgIcon name="heart" :size="19" /><span v-if="!compact">{{ saved ? 'В избранном' : 'В избранное' }}</span>
  </button>
</template>
