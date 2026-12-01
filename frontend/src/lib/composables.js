import { onScopeDispose, ref, shallowRef, watch } from 'vue';

export function useData(source, load) {
  const data = shallowRef(null);
  const error = ref('');
  const loading = ref(false);
  let controller;

  async function reload({ reset = false, quiet = false } = {}) {
    controller?.abort();
    const request = new AbortController();
    controller = request;
    if (reset) data.value = null;
    error.value = '';
    loading.value = true;
    try {
      const result = await load(request.signal);
      if (!request.signal.aborted) data.value = result;
    } catch (cause) {
      if (!request.signal.aborted && (!quiet || !data.value)) error.value = cause.message;
    } finally {
      if (!request.signal.aborted) loading.value = false;
    }
  }

  watch(source, () => reload({ reset: true }), { immediate: true });
  onScopeDispose(() => controller?.abort());
  return { data, error, loading, reload };
}

export function useSubmit() {
  const pending = ref(false);
  const error = ref('');

  async function submit(action) {
    if (pending.value) return;
    pending.value = true;
    error.value = '';
    try {
      await action();
    } catch (cause) {
      error.value = cause.message;
    } finally {
      pending.value = false;
    }
  }

  return { pending, error, submit };
}
