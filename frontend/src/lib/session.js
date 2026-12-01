import { reactive, ref, shallowRef } from 'vue';
import { api } from './api';

export const session = reactive({
  user: null,
  favorites: new Set(),
  unread: 0,
  categories: [],
  cities: {},
});
export const modal = shallowRef(null);
export const toast = ref('');
let timer;

export async function bootstrap() {
  const data = await api('/bootstrap');
  Object.assign(session, data, { favorites: new Set(data.favorites) });
}

export function notify(message) {
  toast.value = message;
  clearTimeout(timer);
  timer = setTimeout(() => { toast.value = ''; }, 3500);
}

export function requireAuth(action) {
  if (session.user) return action?.();
  modal.value = { type: 'auth', action };
}

export async function withAuth(action) {
  return requireAuth(async () => {
    try {
      await action();
    } catch (error) {
      notify(error.message);
    }
  });
}

export function categoryName(id) {
  return session.categories.find(([key]) => key === id)?.[1] ?? 'Другое';
}
