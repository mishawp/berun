<script setup>
import { ago, money, statusLabel } from '../lib/format';
import AvatarIcon from './AvatarIcon.vue';
import FavoriteButton from './FavoriteButton.vue';
import ListingPhoto from './ListingPhoto.vue';
import SvgIcon from './SvgIcon.vue';

defineProps({ items: { type: Array, required: true }, showStatus: Boolean });
defineEmits(['favorite-changed']);
</script>

<template>
  <div class="card-grid">
    <article v-for="(item, index) in items" :key="item.id" class="listing-card">
      <RouterLink :to="'/request/' + item.id" class="listing-link">
        <div class="card-photo"><ListingPhoto :item="item" :eager="index < 4" /></div>
        <div class="card-body">
          <h3>{{ item.title }}</h3>
          <strong class="budget">до {{ money(item.budget) }}</strong>
          <p class="card-description">{{ item.description }}</p>
          <div class="card-author">
            <AvatarIcon :name="item.author" :id="item.owner_id" /><span>{{ item.author }}</span>
            <span v-if="showStatus" class="status" :class="item.status">{{ statusLabel(item.status) }}</span>
          </div>
          <div class="card-meta"><span><SvgIcon name="pin" :size="14" />{{ item.city }}</span><span>{{ ago(item.created) }}</span></div>
        </div>
      </RouterLink>
      <FavoriteButton v-if="item.status === 'active'" :id="item.id" compact @changed="$emit('favorite-changed')" />
    </article>
  </div>
</template>
