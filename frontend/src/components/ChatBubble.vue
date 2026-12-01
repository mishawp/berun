<script setup>
import { money, time } from '../lib/format';
defineProps({ message: Object, mine: Boolean, speaker: String });
</script>

<template>
  <article class="bubble" :class="{mine}">
    <strong v-if="speaker">{{ speaker }}</strong>
    <strong v-if="message.price" class="offer-price">Предложение · {{ money(message.price) }}</strong>
    <p>{{ message.body }}</p>
    <small>{{ time(message.created) }}{{ mine && message.read_at ? ' · прочитано' : '' }}</small>
  </article>
</template>
