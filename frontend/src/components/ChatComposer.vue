<script setup>
import { ref } from 'vue';
import { useSubmit } from '../lib/composables';
import SvgIcon from './SvgIcon.vue';

const props = defineProps({ label: String, send: Function });
const draft = ref('');
const { pending, error, submit } = useSubmit();
function send() {
  const submitted = draft.value;
  submit(async () => {
    await props.send(submitted.trim());
    if (draft.value === submitted) draft.value = '';
  });
}
</script>

<template>
  <form class="composer" @submit.prevent="send">
    <div class="field"><label for="chat-message">{{ label }}</label><textarea id="chat-message" v-model="draft" rows="2" maxlength="3000" required placeholder="Напишите сообщение"></textarea></div>
    <button class="button" type="submit" :disabled="pending" aria-label="Отправить сообщение"><SvgIcon name="send" :size="20" /><span>Отправить</span></button>
    <p v-if="error" class="form-error" role="alert">{{ error }}</p>
  </form>
</template>
