<script setup>
defineProps({ name: String, id: { type: Number, default: 0 } });
</script>

<template>
  <span class="avatar" :class="'avatar-' + id % 5" aria-hidden="true">{{ name?.[0]?.toUpperCase() || '?' }}</span>
</template>
