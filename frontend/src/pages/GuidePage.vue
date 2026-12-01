<script setup>
import BaseLink from '../components/BaseLink.vue';
import GuideSteps from '../components/GuideSteps.vue';
import SvgIcon from '../components/SvgIcon.vue';
</script>

<template>
  <div class="page-head"><h1>Как это работает</h1><p>Berun помогает искать вещи и находить покупателей.</p></div>
  <div class="guide-grid">
    <section class="surface guide">
      <span class="tile-icon"><SvgIcon name="clipboard" /></span><h2>Если хотите купить</h2>
      <GuideSteps /><BaseLink to="/new" icon="plus">Разместить заявку</BaseLink>
    </section>
    <section class="surface guide">
      <span class="tile-icon"><SvgIcon name="search" /></span><h2>Если хотите продать</h2>
      <GuideSteps seller /><BaseLink to="/catalog" icon="search" kind="secondary">Открыть каталог</BaseLink>
    </section>
  </div>
  <div class="surface help-banner">
    <span class="tile-icon"><SvgIcon name="help" /></span>
    <div><h2>Остались вопросы?</h2><p>Откройте справку или напишите в поддержку.</p></div>
    <BaseLink to="/support" kind="secondary">Поддержка</BaseLink>
  </div>
</template>
