<script setup>
import SvgIcon from './SvgIcon.vue';

defineProps({ to: [String, Object], icon: String, kind: { type: String, default: 'button' } });
</script>

<template>
  <RouterLink :to="to" :class="kind">
    <SvgIcon v-if="icon" :name="icon" :size="19" />
    <slot />
  </RouterLink>
</template>
