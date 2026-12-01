<script setup>
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { useRouter } from 'vue-router';
import { money } from '../lib/format';
import { paths } from '../lib/icons';

const props = defineProps({
  items: { type: Array, default: () => [] },
  center: Array,
  editable: Boolean,
  label: { type: String, default: 'Карта заявок' },
});
const emit = defineEmits(['choose']);
const router = useRouter();
const container = ref(null);
const tileError = ref(false);
let map, pin;

function marker(lat, lon, title) {
  return L.marker([lat, lon], {
    title, alt: title,
    icon: L.divIcon({
      className: 'map-pin',
      html: '<svg width="23" height="23" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">' + paths.pin + '</svg>',
      iconSize: [34, 34], iconAnchor: [17, 34],
    }),
  }).addTo(map);
}

function choose({ lat, lng }) {
  if (pin) pin.setLatLng([lat, lng]);
  else pin = marker(lat, lng, 'Место встречи');
  emit('choose', { lat: Number(lat.toFixed(5)), lon: Number(lng.toFixed(5)) });
}

function mountMap() {
  map?.remove();
  pin = null;
  tileError.value = false;
  map = L.map(container.value, { scrollWheelZoom: false }).setView(props.center || [55.7558, 37.6176], props.center ? 11 : 4);
  const tiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19, attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
  }).addTo(map);
  let loaded = false;
  tiles.on('tileload', () => { loaded = true; tileError.value = false; });
  tiles.on('tileerror', () => { if (!loaded) tileError.value = true; });
  if (props.editable) {
    choose(map.getCenter());
    map.on('click', event => choose(event.latlng));
    return;
  }
  const groups = new Map();
  for (const item of props.items) {
    if (item.lat == null || item.lon == null) continue;
    const key = item.lat + ',' + item.lon;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(item);
  }
  const positions = [];
  for (const group of groups.values()) {
    const first = group[0];
    const popup = document.createElement('div');
    popup.className = 'map-popup';
    for (const item of group) {
      const link = document.createElement('a');
      link.href = router.resolve('/request/' + item.id).href;
      link.textContent = item.title + ' · до ' + money(item.budget);
      popup.append(link);
    }
    marker(first.lat, first.lon, group.length === 1 ? first.title : first.city + ' · ' + group.length).bindPopup(popup);
    positions.push([first.lat, first.lon]);
  }
  if (positions.length === 1) map.setView(positions[0], 12);
  else if (positions.length > 1) map.fitBounds(positions, { padding: [35, 35], maxZoom: 12 });
}

onMounted(mountMap);
watch(() => [props.items, props.center], mountMap);
onBeforeUnmount(() => map?.remove());
</script>

<template>
  <div ref="container" class="map" :aria-label="label" @keydown.enter.self="editable && map && choose(map.getCenter())">
    <p v-if="tileError" class="map-status">Подложка карты не загрузилась. Метки остаются доступны.</p>
  </div>
</template>
