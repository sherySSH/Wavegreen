<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ApiError } from '../lib/api'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const username = ref('')
const password = ref('')
const register = ref(false)
const loading = ref(false)
const error = ref('')

async function submit() {
  error.value = ''
  loading.value = true
  try {
    await auth.authenticate(username.value, password.value, register.value)
    await router.push('/')
  } catch (caught) {
    error.value = caught instanceof ApiError ? caught.message : 'Could not connect to the server.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="login-page">
    <section class="login-story">
      <span class="brand-mark">WS</span>
      <div>
        <p class="eyebrow light">Your engineering day, made visible</p>
        <h1>Keep the next move<br /><em>within reach.</em></h1>
        <p class="login-story__copy">
          A calm working set for investigations, root causes, features, and the customer work that cannot wait.
        </p>
      </div>
      <blockquote>“Finish one thing. See the next thing.”</blockquote>
    </section>

    <section class="login-panel">
      <form class="login-form" @submit.prevent="submit">
        <p class="eyebrow">Personal workspace</p>
        <h2>{{ register ? 'Create your account' : 'Welcome back' }}</h2>
        <p>{{ register ? 'Start with an empty, focused board.' : 'Return to your current working set.' }}</p>

        <div v-if="error" class="alert" role="alert">{{ error }}</div>
        <label>
          Username
          <input v-model="username" required minlength="3" maxlength="50" autocomplete="username" placeholder="your.name" />
        </label>
        <label>
          Password
          <input
            v-model="password"
            required
            :minlength="register ? 8 : 1"
            maxlength="72"
            type="password"
            :autocomplete="register ? 'new-password' : 'current-password'"
            placeholder="••••••••"
          />
        </label>
        <button class="button primary wide" :disabled="loading" type="submit">
          {{ loading ? 'Opening workspace…' : register ? 'Create workspace' : 'Open workspace' }}
        </button>
        <button class="switch-auth" type="button" @click="register = !register; error = ''">
          {{ register ? 'Already have an account? Sign in' : 'First time here? Create an account' }}
        </button>
      </form>
    </section>
  </main>
</template>
