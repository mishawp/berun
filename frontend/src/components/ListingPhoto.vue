<script setup>
import { session } from '../lib/session';
import SvgIcon from './SvgIcon.vue';
defineProps({ item: {type: Object, required: true}, eager: Boolean });
</script>

<template>
  <img v-if="item.image" :src="item.image" alt="" :loading="eager ? 'eager' : 'lazy'">
  <div v-else class="photo-placeholder"><SvgIcon :name="session.categories.find(([id]) => id === item.category)?.[2] || 'image'" :size="48" /></div>
</template>
