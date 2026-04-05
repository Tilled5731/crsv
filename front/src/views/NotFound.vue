<template>
  <div class="not-found-page">
    <NavBar />
    
    <div class="not-found-container">
      <div class="not-found-card">
        <div class="not-found-code">
          <span class="code-number">4</span>
          <span class="code-number">0</span>
          <span class="code-number">4</span>
        </div>
        
        <h1 class="not-found-title">Страница не найдена</h1>
        
        <p class="not-found-text">
          Запрашиваемая страница не существует или была перемещена
        </p>
        
        <router-link to="/chats" class="back-link">
          Вернуться к чатам
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import NavBar from '../components/NavBar.vue'
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.not-found-page {
  min-height: 100vh;
  background: #f5f7fa;
}

.not-found-container {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: calc(100vh - 60px);
  padding: 40px 24px;
}

.not-found-card {
  max-width: 500px;
  width: 100%;
  text-align: center;
}

.not-found-code {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-bottom: 32px;
}

.code-number {
  font-size: 120px;
  font-weight: 700;
  color: #3b82f6;
  line-height: 1;
  text-shadow: 4px 4px 0px #e5e7eb;
}

.not-found-title {
  font-size: 24px;
  font-weight: 600;
  color: #1a1a1a;
  margin-bottom: 16px;
}

.not-found-text {
  font-size: 14px;
  color: #6c757d;
  margin-bottom: 32px;
  line-height: 1.5;
}

.back-link {
  display: inline-block;
  background: #3b82f6;
  color: white;
  text-decoration: none;
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  transition: background 0.2s;
}

.back-link:hover {
  background: #2563eb;
}

@media (max-width: 768px) {
  .not-found-container {
    padding: 30px 20px;
  }
  
  .code-number {
    font-size: 80px;
    gap: 15px;
  }
  
  .not-found-title {
    font-size: 20px;
  }
  
  .not-found-text {
    font-size: 13px;
  }
  
  .back-link {
    padding: 10px 20px;
    font-size: 13px;
  }
}

@media (max-width: 480px) {
  .code-number {
    font-size: 60px;
    gap: 10px;
  }
  
  .not-found-title {
    font-size: 18px;
  }
}
</style>