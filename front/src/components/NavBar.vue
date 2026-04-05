<template>
  <nav class="navbar">
    <div class="nav-container">
      <div class="nav-links">
        <router-link to="/chats" class="nav-link">Чаты</router-link>
        <router-link to="/users" class="nav-link">Пользователи</router-link>
        <router-link :to="`/profile/${currentLogin}`" class="nav-link">Профиль</router-link>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const currentLogin = ref('')

onMounted(() => {
  currentLogin.value = localStorage.getItem('login') || ''
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.navbar {
  background: white;
  border-bottom: 1px solid #e5e7eb;
  padding: 0 24px;
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-container {
  max-width: 1200px;
  margin: 0 auto;
}

.nav-links {
  display: flex;
  gap: 32px;
  align-items: center;
}

.nav-link {
  display: inline-block;
  padding: 16px 0;
  color: #6c757d;
  text-decoration: none;
  font-size: 15px;
  font-weight: 500;
  transition: all 0.2s;
  position: relative;
}

.nav-link:hover {
  color: #3b82f6;
}

.nav-link.router-link-active {
  color: #3b82f6;
}

.nav-link.router-link-active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: #3b82f6;
}

@media (max-width: 768px) {
  .navbar {
    padding: 0 16px;
  }

  .nav-links {
    gap: 24px;
  }

  .nav-link {
    padding: 14px 0;
    font-size: 14px;
  }
}

@media (max-width: 480px) {
  .nav-links {
    gap: 16px;
  }

  .nav-link {
    font-size: 13px;
  }
}
</style>