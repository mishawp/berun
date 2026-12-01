const integer = new Intl.NumberFormat('ru-RU');
export const money = amount => integer.format(amount) + ' ₽';
export const plural = (value, forms) => forms[new Intl.PluralRules('ru').select(value)] ?? forms.many;
export function ago(seconds) {
  const minutes = Math.max(0, Math.floor((Date.now() / 1000 - seconds) / 60));
  if (minutes < 1) return 'только что';
  if (minutes < 60) return minutes + ' мин назад';
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return hours + ' ' + plural(hours, {one:'час', few:'часа', many:'часов'}) + ' назад';
  return new Intl.DateTimeFormat('ru', {day:'numeric', month:'short'}).format(seconds * 1000);
}

export const time = seconds => new Intl.DateTimeFormat('ru', {day:'numeric', month:'short', hour:'2-digit', minute:'2-digit'}).format(seconds * 1000);

export const statusLabel = status => ({active:'Активна', closed:'Закрыта', hidden:'Скрыта'})[status] || '';
