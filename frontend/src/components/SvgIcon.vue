<script setup>
import { paths } from '../lib/icons';
defineProps({ name: String, size: {type: Number, default: 21} });
</script>

<template>
  <svg class="icon" :width="size" :height="size" viewBox="0 0 24 24" fill="none" stroke="currentColor"
       stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" v-html="paths[name]"></svg>
</template>
