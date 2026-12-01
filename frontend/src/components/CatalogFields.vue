<script setup>
import { session } from '../lib/session';
const value = defineModel({type: String, default: ''});
defineProps({ kind: String, placeholder: String, id: String, required: Boolean });
</script>

<template>
  <select :id="id" v-model="value" :required="required" :name="kind">
    <option value="">{{ placeholder }}</option>
    <template v-if="kind === 'city'">
      <option v-for="(_, city) in session.cities" :key="city" :value="city">{{ city }}</option>
    </template>
    <template v-else>
      <option v-for="[key, category] in session.categories" :key="key" :value="key">{{ category }}</option>
    </template>
  </select>
</template>
