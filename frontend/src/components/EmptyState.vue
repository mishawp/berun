<script setup>
import SvgIcon from './SvgIcon.vue';
defineProps({ icon: { type: String, default: 'help' }, title: String, text: String });
</script>

<template>
  <section class="empty">
    <SvgIcon :name="icon" :size="30" />
    <h2>{{ title }}</h2>
    <p>{{ text }}</p>
    <slot />
  </section>
</template>
