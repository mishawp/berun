<script setup>
defineProps({ seller: Boolean });
const buyer = ['Создайте заявку на покупку', 'Получите предложения от продавцов', 'Выберите вариант и договоритесь в чате'];
const sellerSteps = ['Найдите заявку на вашу вещь', 'Опишите вещь и предложите цену', 'Согласуйте встречу или доставку в чате'];
</script>

<template>
  <ol class="steps">
    <li v-for="(step, index) in seller ? sellerSteps : buyer" :key="step"><span>{{ index + 1 }}</span><div>{{ step }}</div></li>
  </ol>
</template>
