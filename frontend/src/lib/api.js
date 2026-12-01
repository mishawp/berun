export async function api(path, { method = 'GET', data, signal } = {}) {
  let response;
  try {
    response = await fetch('/api' + path, {
      method, signal,
      ...(data === undefined ? {} : {
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      }),
    });
  } catch (error) {
    if (error.name === 'AbortError') throw error;
    throw new Error('Проверьте подключение к интернету и попробуйте снова.');
  }
  const payload = await response.json().catch(() => ({}));
  if (response.ok) return payload;
  let message = 'Не удалось выполнить действие. Попробуйте ещё раз.';
  if (typeof payload.detail === 'string') message = payload.detail;
  else if (response.status === 413) message = 'Файл слишком большой.';
  else if (response.status === 422) message = 'Проверьте поля формы и попробуйте снова.';
  throw Object.assign(new Error(message), { status: response.status });
}

export function queryString(values) {
  return new URLSearchParams(Object.entries(values).filter(([, value]) => value !== '' && value != null)).toString();
}
