<script setup>
import { api } from '../lib/api';
import { useData } from '../lib/composables';
import { modal, requireAuth, session } from '../lib/session';
import RequestState from '../components/RequestState.vue';
import SvgIcon from '../components/SvgIcon.vue';
import TicketRows from '../components/TicketRows.vue';

const faqs = [
  ['Как создать заявку?', 'Нажмите «Разместить заявку», укажите вещь, город и максимальный бюджет. После публикации продавцы смогут отправлять вам предложения.'],
  ['Как предложить свою вещь?', 'Найдите подходящую заявку через поиск или карту, нажмите «Предложить товар», опишите состояние вещи и укажите цену. Ответ появится в сообщениях.'],
  ['Как связаться с покупателем?', 'Напишите через Berun. Если покупатель добавил номер телефона, после входа в аккаунт появится кнопка «Показать телефон».'],
  ['Как закрыть заявку?', 'Откройте заявку в личном кабинете и нажмите «Закрыть заявку». Она исчезнет из каталога, а переписка останется доступной.'],
  ['Как пожаловаться на заявку?', 'Нажмите «Пожаловаться» в карточке заявки. Укажите, что случилось. Ответ поддержки появится в разделе «Мои обращения».'],
];
const { data, loading, error, reload } = useData(() => session.user?.id, signal =>
  session.user ? api('/tickets', { signal }) : Promise.resolve([]));
function createTicket() {
  requireAuth(() => { modal.value = { type:'ticket' }; });
}
</script>

<template>
  <div class="page-head"><h1>Поддержка</h1><p>Ответы на частые вопросы и помощь команды Berun.</p></div>
  <div class="support-layout">
    <section class="surface faq">
      <h2>Частые вопросы</h2>
      <details v-for="[question, answer] in faqs" :key="question"><summary>{{ question }}</summary><p>{{ answer }}</p></details>
    </section>
    <section class="surface support-side">
      <h2>Написать в поддержку</h2><p>Расскажите, что случилось. Ответ появится в ваших обращениях.</p>
      <button class="button" @click="createTicket"><SvgIcon name="message" :size="19" />Создать обращение</button>
    </section>
  </div>
  <section v-if="session.user" class="surface ticket-section">
    <h2>Мои обращения</h2>
    <RequestState :error="error" :loading="loading && !data" @retry="reload()"><TicketRows :items="data || []" /></RequestState>
  </section>
</template>
